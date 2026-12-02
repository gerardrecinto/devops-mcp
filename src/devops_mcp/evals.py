"""Score recorded agent runs against what a good run must do.

An agent is only as reliable as its tool calls. This checks a saved trace of tool
calls against a scenario, with no model call and no network, so it runs in CI.

    python -m devops_mcp.evals examples/eval_scenarios.json examples/eval_traces.json

Scenario fields (all but id and must_call are optional):

    id            name of the scenario, also the key in the traces file
    must_call     tools that must appear, in this order (other calls may sit between)
    must_not_call tools that must never appear
    max_calls     most calls allowed in the run
    no_repeats    fail on the same tool with the same args twice (default true)

A trace is a list of {"tool": name, "args": {...}}. Exit code 1 if any scenario fails.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Result:
    scenario: str
    problems: list[str] = field(default_factory=list)
    calls: int = 0

    @property
    def passed(self) -> bool:
        return not self.problems


def _key(call: dict[str, Any]) -> str:
    return json.dumps([call.get("tool"), call.get("args", {})], sort_keys=True)


def score(scenario: dict[str, Any], trace: list[dict[str, Any]] | None) -> Result:
    """Check one trace against one scenario."""
    result = Result(scenario=scenario["id"], calls=len(trace or []))
    if trace is None:
        result.problems.append("no trace recorded")
        return result
    tools = [call.get("tool") for call in trace]

    position = 0
    for wanted in scenario.get("must_call", []):
        try:
            position = tools.index(wanted, position) + 1
        except ValueError:
            late = " (called, but out of order)" if wanted in tools else ""
            result.problems.append(f"missing {wanted}{late}")

    for banned in scenario.get("must_not_call", []):
        if banned in tools:
            result.problems.append(f"called {banned}, which is not allowed here")

    limit = scenario.get("max_calls")
    if limit is not None and len(trace) > limit:
        result.problems.append(f"{len(trace)} calls, limit is {limit}")

    if scenario.get("no_repeats", True):
        seen: set[str] = set()
        for call in trace:
            key = _key(call)
            if key in seen:
                result.problems.append(
                    f"repeated {call.get('tool')} with the same args"
                )
                break
            seen.add(key)
    return result


def run(
    scenarios: list[dict[str, Any]], traces: dict[str, list[dict[str, Any]]]
) -> list[Result]:
    return [score(s, traces.get(s["id"])) for s in scenarios]


def report(results: list[Result]) -> str:
    lines = []
    for r in results:
        lines.append(
            f"{'PASS' if r.passed else 'FAIL'}  {r.scenario}  ({r.calls} calls)"
        )
        lines.extend(f"      {p}" for p in r.problems)
    passed = sum(r.passed for r in results)
    lines.append(f"{passed}/{len(results)} scenarios passed")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print(
            "usage: python -m devops_mcp.evals SCENARIOS.json TRACES.json",
            file=sys.stderr,
        )
        return 2
    try:
        with open(args[0]) as f:
            scenarios = json.load(f)
        with open(args[1]) as f:
            traces = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"devops-mcp evals: {exc}", file=sys.stderr)
        return 2
    results = run(scenarios, traces)
    print(report(results))
    return 0 if all(r.passed for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
