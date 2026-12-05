"""Step 11: measure reliability instead of eyeballing it.

Runs every case in evals/cases.jsonl several times with the vague tools (step 4) and the
clear tools (step 5). Behaviour is checked in code: right tool, no wrong tool, key facts present.
A model judge answers one narrow question: is the answer supported by the tool outputs?

    uv run python lab/step11_evals.py --trials 3
    uv run python lab/step11_evals.py --trials 1 --no-judge     # faster, cheaper
"""
import argparse
import json
import time
from pathlib import Path

from pydantic import BaseModel

from agent_loop import AgentRun, run_agent
from common import get_client, get_model
from tool_specs import CLEAR_FUNCTIONS, CLEAR_TOOLS, VAGUE_FUNCTIONS, VAGUE_TOOLS

HERE = Path(__file__).parent
TOOL_SETS = {"vague": (VAGUE_TOOLS, VAGUE_FUNCTIONS), "clear": (CLEAR_TOOLS, CLEAR_FUNCTIONS)}


class Verdict(BaseModel):
    grounded: bool
    reason: str


JUDGE_INSTRUCTIONS = (
    "You grade a customer-support answer. Reply grounded=true only if every fact about orders, "
    "dates, amounts or statuses in the answer appears in the tool outputs. Saying it does not know, "
    "or giving general knowledge that is not about this customer's orders, is grounded. "
    "Give a one-sentence reason."
)


def load_cases(path: Path = HERE / "evals" / "cases.jsonl") -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def check(case: dict, run: AgentRun) -> dict:
    """Deterministic checks: cheap, exact, and the same every time."""
    called = {call["function"] for call in run.tool_calls}
    expected, forbidden = set(case["expect"]), set(case["forbid"])
    right_tool = expected <= called if expected else not called
    answer = run.answer.lower()
    missing = [fact for fact in case["must_include"] if fact.lower() not in answer]
    return {
        "right_tool": right_tool and not (called & forbidden),
        "facts": not missing,
        "called": sorted(c for c in called if c),
        "missing_facts": missing,
    }


def judge(client, model: str, case: dict, run: AgentRun) -> Verdict:
    evidence = "\n".join(f"{c['tool']}({c['arguments']}) -> {c['output']}" for c in run.tool_calls) or "(no tools called)"
    response = client.responses.parse(
        model=model,
        instructions=JUDGE_INSTRUCTIONS,
        input=f"Question: {case['question']}\n\nTool outputs:\n{evidence}\n\nAnswer:\n{run.answer}",
        text_format=Verdict,
    )
    return response.output_parsed


def summarise(rows: list[dict]) -> dict:
    total = len(rows) or 1
    rate = lambda key: sum(r[key] for r in rows) / total  # noqa: E731
    return {"runs": len(rows), "right_tool": rate("right_tool"), "facts": rate("facts"),
            "grounded": rate("grounded"), "pass": rate("pass")}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=3, help="runs per case per tool set")
    parser.add_argument("--no-judge", action="store_true", help="skip the model judge")
    args = parser.parse_args()

    client, model = get_client(), get_model()
    cases = load_cases()
    rows = []
    for set_name, (tools, functions) in TOOL_SETS.items():
        for case in cases:
            for trial in range(args.trials):
                run = run_agent(case["question"], tools, functions, client=client, model=model, verbose=False)
                result = check(case, run)
                verdict = None if args.no_judge else judge(client, model, case, run)
                result["grounded"] = True if verdict is None else verdict.grounded
                result["pass"] = result["right_tool"] and result["facts"] and result["grounded"]
                rows.append({"tool_set": set_name, "case": case["id"], "trial": trial,
                             "answer": run.answer, "judge_reason": verdict and verdict.reason, **result})
                print("." if result["pass"] else "F", end="", flush=True)
    print()

    print(f"\n{'tool set':<10}{'runs':>6}{'right tool':>12}{'facts':>8}{'grounded':>10}{'pass':>8}")
    summary = {}
    for set_name in TOOL_SETS:
        s = summary[set_name] = summarise([r for r in rows if r["tool_set"] == set_name])
        print(f"{set_name:<10}{s['runs']:>6}{s['right_tool']:>12.0%}{s['facts']:>8.0%}{s['grounded']:>10.0%}{s['pass']:>8.0%}")

    print("\nFailures (read these before changing anything):")
    for r in rows:
        if not r["pass"]:
            why = [k for k in ("right_tool", "facts", "grounded") if not r[k]]
            print(f"  [{r['tool_set']}] {r['case']} #{r['trial']}: failed {', '.join(why)}; called {r['called']}"
                  + (f"; judge: {r['judge_reason']}" if not r["grounded"] else ""))

    out = HERE / "evals" / "results" / f"{time.strftime('%Y%m%d-%H%M%S')}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"model": model, "trials": args.trials, "summary": summary, "rows": rows}, indent=2))
    print(f"\nSaved {out.relative_to(HERE.parent)}")


if __name__ == "__main__":
    main()
