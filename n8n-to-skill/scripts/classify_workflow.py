#!/usr/bin/env python3
"""Classify n8n workflow nodes and linearise the graph from its trigger(s).

Usage: classify_workflow.py <workflow.json>
No args: runs the embedded self-check.
"""

import json
import sys

LOGIC_TYPES = {
    "set",
    "if",
    "switch",
    "merge",
    "filter",
    "sort",
    "aggregate",
    "itemLists",
    "dateTime",
    "html",
    "htmlExtract",
    "markdown",
    "crypto",
    "noOp",
    "compareDatasets",
    "splitInBatches",
    "editFixedFields",
}
OPAQUE_TYPES = {"code", "function", "functionItem", "executeCommand"}
TRIGGER_SUFFIXES = ("Trigger",)
TRIGGER_TYPES = {
    "webhook",
    "manualTrigger",
    "chatTrigger",
    "mcpTrigger",
    "scheduleTrigger",
}


def short_type(full_type):
    # "n8n-nodes-base.httpRequest" -> "httpRequest"
    return full_type.rsplit(".", 1)[-1]


def classify(node):
    t = short_type(node.get("type", ""))
    group = node.get("group") or []
    if (
        t in TRIGGER_TYPES
        or t.endswith(TRIGGER_SUFFIXES)
        or "trigger" in group
        or "schedule" in group
    ):
        return "TRIGGER"
    if t in LOGIC_TYPES:
        return "LOGIC"
    if t in OPAQUE_TYPES:
        return "OPAQUE"
    return "INTEGRATION"


def linearise(nodes, connections):
    by_name = {n["name"]: n for n in nodes}
    classified = {name: classify(n) for name, n in by_name.items()}

    incoming = {name: 0 for name in by_name}
    for src, outputs in connections.items():
        for targets in outputs.get("main", []):
            for edge in targets:
                incoming[edge["node"]] = incoming.get(edge["node"], 0) + 1

    triggers = [name for name, cls in classified.items() if cls == "TRIGGER"]
    if not triggers:
        triggers = [name for name, cnt in incoming.items() if cnt == 0]

    order = []
    branches = {}
    seen = set()
    queue = list(triggers)
    while queue:
        name = queue.pop(0)
        if name in seen or name not in by_name:
            continue
        seen.add(name)
        order.append(name)
        outputs = connections.get(name, {}).get("main", [])
        if len(outputs) > 1:
            branches[name] = {
                f"output_{i}": [edge["node"] for edge in targets]
                for i, targets in enumerate(outputs)
            }
        for targets in outputs:
            for edge in targets:
                queue.append(edge["node"])

    return {
        "triggers": triggers,
        "order": order,
        "branches": branches,
        "classification": classified,
        "unreached": [n for n in by_name if n not in seen],
    }


def main():
    with open(sys.argv[1]) as f:
        wf = json.load(f)
    result = linearise(wf["nodes"], wf.get("connections", {}))
    print(json.dumps(result, indent=2))


def _selftest():
    nodes = [
        {"name": "Webhook", "type": "n8n-nodes-base.webhook"},
        {"name": "IF", "type": "n8n-nodes-base.if"},
        {"name": "Slack", "type": "n8n-nodes-base.slack"},
        {"name": "Code", "type": "n8n-nodes-base.code"},
    ]
    connections = {
        "Webhook": {"main": [[{"node": "IF"}]]},
        "IF": {"main": [[{"node": "Slack"}], [{"node": "Code"}]]},
    }
    r = linearise(nodes, connections)
    assert r["triggers"] == ["Webhook"]
    assert r["classification"]["Slack"] == "INTEGRATION"
    assert r["classification"]["Code"] == "OPAQUE"
    assert r["classification"]["IF"] == "LOGIC"
    assert set(r["order"]) == {"Webhook", "IF", "Slack", "Code"}
    assert r["branches"]["IF"] == {"output_0": ["Slack"], "output_1": ["Code"]}
    print("selftest ok")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main()
    else:
        _selftest()
