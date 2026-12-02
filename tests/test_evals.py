import json

from devops_mcp.evals import main, report, run, score

SCENARIO = {
    "id": "s",
    "must_call": ["a", "b"],
    "must_not_call": ["post"],
    "max_calls": 3,
}


def call(tool, **args):
    return {"tool": tool, "args": args}


def test_good_run_passes():
    result = score(SCENARIO, [call("a"), call("b")])
    assert result.passed and result.calls == 2


def test_missing_tool_fails():
    assert score(SCENARIO, [call("a")]).problems == ["missing b"]


def test_wrong_order_is_named():
    problems = score(SCENARIO, [call("b"), call("a")]).problems
    assert problems == ["missing b (called, but out of order)"]


def test_other_calls_between_are_fine():
    assert score(SCENARIO, [call("a"), call("x"), call("b")]).passed


def test_banned_tool_fails():
    assert (
        "called post, which is not allowed here"
        in score(SCENARIO, [call("a"), call("b"), call("post")]).problems
    )


def test_call_budget():
    problems = score(SCENARIO, [call("a"), call("b"), call("x"), call("y")]).problems
    assert problems == ["4 calls, limit is 3"]


def test_same_call_twice_fails_but_different_args_do_not():
    assert (
        "repeated a with the same args"
        in score(SCENARIO, [call("a", n=1), call("a", n=1), call("b")]).problems
    )
    assert score(SCENARIO, [call("a", n=1), call("a", n=2), call("b")]).passed


def test_repeats_can_be_allowed():
    scenario = {**SCENARIO, "no_repeats": False}
    assert score(scenario, [call("a"), call("a"), call("b")]).passed


def test_missing_trace_fails():
    assert score(SCENARIO, None).problems == ["no trace recorded"]


def test_report_and_exit_code(tmp_path, capsys):
    scenarios = tmp_path / "s.json"
    traces = tmp_path / "t.json"
    scenarios.write_text(json.dumps([SCENARIO, {**SCENARIO, "id": "t"}]))
    traces.write_text(json.dumps({"s": [call("a"), call("b")], "t": [call("a")]}))
    assert main([str(scenarios), str(traces)]) == 1
    out = capsys.readouterr().out
    assert "PASS  s" in out and "FAIL  t" in out and "1/2 scenarios passed" in out


def test_bad_input_exits_2(capsys):
    assert main(["nope.json", "nope2.json"]) == 2
    assert main([]) == 2


def test_shipped_examples_run_and_the_repeat_is_caught(capsys):
    assert main(["examples/eval_scenarios.json", "examples/eval_traces.json"]) == 1
    out = capsys.readouterr().out
    assert "PASS  stuck-deployment" in out
    assert "repeated jenkins_get_build_log" in out
    assert report(run([], {})) == "0/0 scenarios passed"
