#!/usr/bin/env python3
"""Check that the skill names only tools, parameters and model ids the hosted server has.

.github/hosted-tools.json is the hosted server's tool list, names and allowed values only.
Names written as code are checked, each against all the tools together. A model's name in
prose, such as Meshy 7, is not.

  check_skill_names.py                         check skills/ and mcp_config.json against it
  check_skill_names.py --update tools.json     rewrite it from a saved tools/list response, asked
                                               for as the plugin connects (with an API key)

After an update, run the check and fix what it reports.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL_LIST = Path(".github/hosted-tools.json")

URL = re.compile(r"https?://\S+")
CODE = re.compile(r"`([^`\n]+)`")
SNAKE = re.compile(r"(?<![\w/.-])[a-z][a-z0-9]*(?:_[a-z0-9]+)+(?![\w-])")
MODEL = re.compile(r"(?<![\w/@-])(?:meshy|nano-banana)-[a-z0-9]+(?:[.-][a-z0-9]+)*")
WORD = re.compile(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*")
MODEL_PARAMETERS = ("ai_model", "texture_model")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def names_in(text):
    """The names one line of the skill mentions: (models, other names)."""
    text = URL.sub("", text)
    models = set(MODEL.findall(text))
    names = set(SNAKE.findall(text))
    for code in CODE.findall(text):
        code = code.strip()
        if WORD.fullmatch(code) and code not in models:
            # `prices.geometry` is a path of result fields; `t-pose` is one value.
            names.update(code.split(".") if "-" not in code else [code])
    return models, names


def check(root):
    tool_list = load(root / TOOL_LIST)
    servers = load(root / "mcp_config.json")["mcpServers"]
    models, names = set(), set(servers)
    for tool, spec in tool_list["tools"].items():
        names.add(tool)
        names.update(spec["results"])
        for parameter, values in spec["parameters"].items():
            names.add(parameter)
            names.update(values)
            if parameter in MODEL_PARAMETERS:
                models.update(values)

    known_tools = set(tool_list["card_tools"]) | set(tool_list["tools"])
    problems = []
    disabled_non_card = set()
    for server, config in servers.items():
        disabled = config.get("disabledTools", [])
        disabled_set = set(disabled)
        problems += [f"mcp_config.json: {server} does not disable card tool {t}"
                     for t in tool_list["card_tools"] if t not in disabled_set]
        problems += [f"mcp_config.json: {server} disables {t}, which is not in the hosted server's tool list"
                     for t in disabled if t not in known_tools]
        disabled_non_card |= disabled_set & set(tool_list["tools"])

    for path in sorted((root / "skills").rglob("*.md")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            where = f"{path.relative_to(root)}:{number}"
            used_models, used_names = names_in(line)
            problems += [f"{where}: the hosted server takes no model {m}" for m in sorted(used_models - models)]
            problems += [f"{where}: the hosted server has no tool, parameter, value or result field {n}"
                         for n in sorted(used_names - names)]
            problems += [f"{where}: tool {t} is disabled in mcp_config.json"
                         for t in sorted(used_names & disabled_non_card)]
    return problems


def fields(schema):
    """Every field name of a JSON schema, nested ones too."""
    found = set()
    if isinstance(schema, dict):
        for name, value in (schema.get("properties") or {}).items():
            found |= {name} | fields(value)
        for key in ("items", "additionalProperties"):
            found |= fields(schema.get(key))
    return found


def update(root, source):
    response = load(source)
    response = response.get("result", response)
    path = root / TOOL_LIST
    card_tools = load(path)["card_tools"]
    tools = {}
    for tool in sorted(response["tools"], key=lambda t: t["name"]):
        if tool["name"] in card_tools:
            continue
        parameters = (tool["inputSchema"].get("properties") or {}).items()
        tools[tool["name"]] = {
            "parameters": {name: p.get("enum") or (p.get("items") or {}).get("enum") or [] for name, p in parameters},
            "results": sorted(fields(tool.get("outputSchema"))),
        }
    lines = [f'    {json.dumps(name)}: {json.dumps(spec)}' for name, spec in tools.items()]
    path.write_text('{\n  "card_tools": ' + json.dumps(card_tools) + ',\n  "tools": {\n'
                    + ",\n".join(lines) + "\n  }\n}\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--update", type=Path, metavar="tools.json")
    args = parser.parse_args()
    if args.update:
        update(ROOT, args.update)
        print(f"{TOOL_LIST} rewritten")
        return 0
    problems = check(ROOT)
    for problem in problems:
        print(problem, file=sys.stderr)
    if not problems:
        print("Every tool, parameter and model id the skill writes as code is in the hosted server's tool list.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
