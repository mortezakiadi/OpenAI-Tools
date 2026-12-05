# OpenAI Tools Lab: from one API call to a safe, evaluated agent

[![tests](https://github.com/mortezakiadi/OpenAI-Tools/actions/workflows/tests.yml/badge.svg)](https://github.com/mortezakiadi/OpenAI-Tools/actions/workflows/tests.yml)

A hands-on lab for engineers who build AI solutions with customers (forward-deployed, solutions and applied AI engineers).
In about half a day, learners go from a single Responses API call to an agent that:

- calls tools through a loop they wrote themselves, then through the OpenAI Agents SDK
- remembers context, and knows what that costs
- shares its tools over MCP with both the Agents SDK and Codex
- asks a person before it moves money, and ignores instructions hidden in tool output
- gets measured with an eval suite instead of being judged by eye

Every step is a short script you run, predict and then change. The domain is a fake order desk, so nobody needs real data or a real backend.

Companion lab: [Agent to MCP (Claude edition)](https://mortezakiadi.github.io/Agent-to-MCP/) teaches the same loop with the Claude API. Same concepts on two platforms, different SDK calls.

## What you'll be able to do

By the end, a learner can, without help:

1. Write an agent loop on the Responses API that runs only allow-listed tools and returns each result with its `call_id`.
2. Explain why vague tool names and descriptions cause wrong tool calls, then fix them and show the difference in numbers.
3. Choose between sending the history yourself, `previous_response_id` and an Agents SDK session, and say what each costs.
4. Publish tools once over MCP and use them from the Agents SDK and from Codex, with the same approval rule in both.
5. Protect a tool that changes data with least privilege, a human approval step and validation in code.
6. Spot and contain a prompt injection that arrives through tool output.
7. Build an eval that checks tool choice and facts in code, adds a narrow model judge, and turns failures into fixes.

## Competency map

| Competency | Steps | Evidence a learner can show |
|---|---|---|
| API and tool integration | 1-3, 7 | A working loop; explains `function_call`, `call_id` and `function_call_output` |
| Agent reliability | 4-5, 11 | Tool-selection accuracy before and after rewriting the tool descriptions |
| Context and memory | 6, 7 | Picks a memory strategy for a use case and explains its token cost and data retention |
| MCP and Codex workflows | 8, Codex section | One MCP server serving two clients; a Codex change reviewed and tested |
| Permissions and responsible deployment | 9 | Approval threshold plus code-level rules; explains why the prompt is not a control |
| Defensive security review | 10 | Names the injection path, shows two independent layers that stop it |
| Evaluation | 11 | New eval cases, a pass-rate report and a diagnosed failure |

## Prerequisites

- Comfortable reading and editing Python (functions, dicts, JSON)
- A terminal, [uv](https://docs.astral.sh/uv/), and Python 3.11 or newer
- An OpenAI API key with access to a current model; Codex CLI for the Codex section

New to agents? Do [Agent to MCP](https://mortezakiadi.github.io/Agent-to-MCP/) first, or run steps 1-3 slowly.

## Setup (once)

```bash
git clone https://github.com/mortezakiadi/OpenAI-Tools.git && cd OpenAI-Tools
uv sync
export OPENAI_API_KEY=...      # never commit it or show it on screen
export OPENAI_MODEL=...        # a current model ID from the OpenAI models page
uv run python lab/step0_setup_check.py
```

Prefer a file? Copy `.env.example` to `.env` and run each step with `uv run --env-file .env python lab/<step>.py`.

| step 0 says | what to do |
|---|---|
| `OPENAI_API_KEY is not set` | export it in the same terminal you run the steps from |
| `The API key was rejected` | create a new key; check it belongs to the right project |
| `Model ... was not found` | copy the model ID again; check the project has access to it |
| `Rate limited or out of credit` | check usage limits and billing for the project |
| `Could not reach the API` | network, proxy or VPN; try `curl https://api.openai.com` |

## The steps

Run each with `uv run python lab/<file>`. Predict what will happen before every run.

| # | File | What you see | The point |
|---|---|---|---|
| **Module 1: the loop** (40 min) | | | |
| 0 | `step0_setup_check.py` | versions and a pass line | separate setup problems from lab problems |
| 1 | `step1_no_tools.py` | the model can't see the order | models don't know your data |
| 2 | `step2_tool_request.py` | a `function_call`, no answer | the model asks; your code runs |
| 3 | `step3_agent_loop.py` (type it live from `_STARTER`) | the loop answers | Ask, remember, stop?, run, report back |
| **Module 2: reliability and memory** (30 min) | | | |
| 4 | `step4_break_it.py` | wrong answers that move around | vague tools force the model to guess |
| 5 | `step5_fix_it.py` | right answers, same functions | names and descriptions are the interface |
| 6 | `step6_context_memory.py` | three follow-ups, three token counts | memory is a design choice with a cost |
| **Module 3: SDK, MCP and Codex** (45 min) | | | |
| 7 | `step7_agents_sdk.py` | same agent, session resolves "that one" | the SDK runs the loop; you own the decisions |
| 8 | `orders_mcp_server.py` + `step8_mcp_agent.py` | tools discovered, refund marked not read-only | publish once, use from any MCP client |
| - | Codex (below) | Codex uses the same server, asks before refunds | same rule, second client |
| **Module 4: safe and measured** (50 min) | | | |
| 9 | `step9_permissions.py` | $5 runs, $58 asks you, $500 refused even if you approve | least privilege, approval, validation in code |
| 10 | `step10_prompt_injection.py` | a note tries to order a $500 refund | treat tool output as data; layer defences |
| 11 | `step11_evals.py` | pass rates for vague vs clear tools | measure reliability; read failures before fixing |

Step 8 needs the server running in a second terminal: `uv run python lab/orders_mcp_server.py` (serves `http://127.0.0.1:8000/mcp`).

## Codex

Codex connects to the same MCP server as step 8.

1. Start the server: `uv run python lab/orders_mcp_server.py`
2. Connect Codex, either way:
   - trust this project in Codex, and it reads [`.codex/config.toml`](.codex/config.toml), or
   - run `codex mcp add orders --url http://127.0.0.1:8000/mcp`, then add `default_tools_approval_mode = "writes"` under `[mcp_servers.orders]` in `~/.codex/config.toml`
3. Ask Codex: *"Using the orders tools, where is A-1042 and was A-0977 refunded?"* The read-only tools run without a prompt.
4. Ask: *"Refund $10 on A-1042, it arrived late."* Codex asks first, because `orders_issue_refund` is not marked read-only. Step 8 applies the same rule in the Agents SDK.
5. Use Codex as an engineering partner: start it with `codex --sandbox workspace-write --ask-for-approval on-request` and give it skill-check task 1. [`AGENTS.md`](AGENTS.md) tells Codex this repo's rules. Review the diff and run `uv run pytest` before you accept anything.

Codex options change between releases: check `codex --help` and the Codex docs if a flag has moved.

## Skill check and facilitation

- [`docs/SKILL_CHECK.md`](docs/SKILL_CHECK.md): three tasks learners do on their own, with observable pass criteria.
- [`docs/FACILITATOR_GUIDE.md`](docs/FACILITATOR_GUIDE.md): agenda, predict-then-run prompts, common failures, and how to tell a missing prerequisite from unclear instructions or a lab defect.

## How this lab is tested

A lab that breaks in front of a room teaches the wrong lesson. So every push runs:

- **Unit tests** for the hand-written loop, the business rules, approvals, the output guardrail and eval scoring. They use a scripted model, so they need no key.
- **An MCP test over real HTTP**: the Agents SDK runs read-only tools and pauses on the refund.
- **A smoke test of every step script** against [`tests/fake_openai_server.py`](tests/fake_openai_server.py), a tiny stand-in for the Responses API. It catches wiring mistakes. It says nothing about model quality: that's what step 11 is for.

```bash
uv run pytest
```

## Safety notes

- All data is fake. Refunds only change an in-memory dict.
- Keys come from the environment and are never printed. `.env` is git-ignored.
- `previous_response_id` (step 6) relies on stored responses. Check that fits the customer's data-retention rules.
- The Agents SDK sends traces to your OpenAI dashboard by default. Set `OPENAI_AGENTS_DISABLE_TRACING=1` where that isn't allowed.

## Author

Built by [Morteza Kiadi](https://github.com/mortezakiadi): engineer and technical educator who builds hands-on labs for AI engineers.
