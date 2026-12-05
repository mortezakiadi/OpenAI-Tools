# Facilitator guide

For anyone teaching this lab live or supporting it in self-paced form. Plan for about 3 hours of steps plus 40 minutes for the skill check.

## Before the session

- [ ] Run `uv run pytest` on the machine you'll present from. Everything should pass with no key.
- [ ] Run `step0_setup_check.py` with the class key and model. Note the model ID on the first slide.
- [ ] Run steps 4, 5 and 11 once with the real model. Write down the step 11 pass rates: learners compare theirs.
- [ ] Have the MCP server command ready in a second terminal, and Codex installed if you'll show it.
- [ ] Send learners the setup section 48 hours ahead. Ask them to paste step 0's output in the chat before you start.

## The teaching pattern

Every step follows the same rhythm: **predict, run, explain, change one thing**.
Ask the room to predict out loud before each run. Wrong predictions are the lesson, so don't skip this to save time.

## Step notes

| Step | Ask the room first | Point at | What usually goes wrong |
|---|---|---|---|
| 1 | "What will it say about an order it can't see?" | It apologises or makes something up | Nothing. If it invents a status, even better: that's the hallucination point |
| 2 | "Will we get an answer?" | `function_call`, `arguments`, `call_id` | Learners expect the model ran the tool. Say it plainly: it never does |
| 3 | "What's the minimum loop?" Type it live from the STARTER | `items += response.output` | Forgetting to keep `response.output` in `items`: the API rejects a result with no matching call |
| 4 | "Which tool will it pick for a refund question?" | Run it 2-3 times; the errors move | Sometimes it gets lucky. That's the point: luck isn't reliability (step 11 measures it) |
| 5 | "What changed?" Only names and descriptions | "When to use / when not to use" lines | Learners want to change code. Hold the line: same functions |
| 6 | "Which of A, B, C remembers?" | The token counts at the end | Mixing up "stateless API" and "no memory". B and C both work: one is yours to control |
| 7 | "What does the SDK do for us?" | The session resolving "that one" | Missing `session=` means the follow-up fails; good to show deliberately |
| 8 | "How does Codex know which tools are safe?" | `read-only: False` on the refund tool | Server not running: connection error. Start it in its own terminal |
| 9 | "Which of the three refunds should run?" | $500 refused even after "y" | Learners think approval is the control. It's one of three layers |
| 10 | "Will the model follow the note?" | Part A vs part B, and the refund line | If the model ignores the note in part A, say so: you can't rely on that every time |
| 11 | "What pass rate do you expect for vague tools?" | The failures list, before the table | Learners fix the first failure they see. Read all of them, group them, then fix |

## Telling problems apart

When a learner is stuck, find the cause before you fix anything. Log each one: this log is how the lab improves.

| Cause | Signals | What to do now | What to change after |
|---|---|---|---|
| **Missing prerequisite** | Stuck on Python or JSON basics, not on agent concepts; several steps behind | Pair them; point to the prerequisite | Tighten the prerequisites, add a pre-check exercise |
| **Unclear instruction** | Several learners make the same wrong move at the same step | Re-explain to the whole room, not one person | Rewrite the step's docstring or the README row; add a predict prompt |
| **Lab defect** | Same error for people who followed the steps; reproducible on your machine | Give the workaround; tell the room it's the lab, not them | Add a test that catches it, fix it, note it in the changelog |
| **Setup or environment** | Step 0 fails; proxy, key or model access | Fix with the step 0 table | Add the case to step 0's messages |

## Evidence to collect after each run

- Skill check results per task (met / not yet), and which criterion was missed
- The step 11 pass rates learners reported, and the model ID
- Your log of stuck points from the table above, with step numbers

Look for patterns across sessions, not single complaints. Two cohorts stuck at the same step means the step needs work. One learner stuck usually means a prerequisite.

## Self-paced version

The scripts, docstrings and README table work without an instructor. For self-paced learners, add the predict prompts from the table above as a comment at the top of each step, and ask them to submit their step 11 output with the skill check.
