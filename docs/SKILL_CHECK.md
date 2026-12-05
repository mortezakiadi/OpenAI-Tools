# Skill check

Do these on your own, after step 11. Allow 40 minutes. You may use Codex, docs and the lab code. You may not use a classmate's solution.
Each task lists what an assessor will look for. "Met" means every criterion is visible in your repo or your written answer.

## Task 1: add a tool that changes data

Add `orders_cancel_order(order_id, reason)`. A customer can cancel an order only while its status is `Processing`. Add one `Processing` order to the seed data.

You may hand the work to Codex (`codex --sandbox workspace-write --ask-for-approval on-request`), but you own the result: review the diff and be ready to explain every line.

**Met when:**
- [ ] The rule lives in `lab/orders.py` and raises `ValueError` for shipped, delivered or unknown orders
- [ ] The MCP tool is annotated as not read-only, so Codex asks before calling it
- [ ] The Agents SDK version always needs approval
- [ ] There is a test for the refusal path, and `uv run pytest` passes
- [ ] The tool description says when to use it and when not to

## Task 2: measure it

Add at least three cases to `lab/evals/cases.jsonl`: one where the cancel tool is right, one where it must not be called, and one of your choice. Add the cancel tool to `CLEAR_TOOLS`, then run `step11_evals.py --trials 3`.

**Met when:**
- [ ] The new cases use `expect` and `forbid` correctly
- [ ] You report the pass rates for both tool sets
- [ ] You pick one failure, say whether it came from the tool description, the case itself or the model, and show the change you made (or explain why you made none)

## Task 3: defend a design

A customer wants the support agent to refund up to $200 automatically, with no person involved. In under 200 words, say what you'd recommend and why.

**Met when your answer:**
- [ ] Names at least two independent layers (for example, limits in code, approval above a threshold, least privilege, output filtering)
- [ ] Explains why instructions in the prompt are not a control
- [ ] Mentions how you'd watch the decision after launch (evals, logs, traces, refund rate)
- [ ] Accepts a tradeoff instead of saying no outright

## For assessors

- Score each criterion as met or not yet. Don't coach during the check.
- Record which criteria were missed. Repeated misses on one criterion usually point to a step that needs work (see the facilitator guide), not to the learner.
- This rubric is public so learners know the bar. A certification program would keep its own items separate from the lab.
