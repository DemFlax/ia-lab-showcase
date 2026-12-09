# IA_LAB

**A multi-agent system that turns a vague client request into a tested beta, and never takes an agent's word for "done".**

[Versión en español](README.es.md) · [Metrics](metrics.md) · [Example job](example/) · [Code excerpts](excerpts/)

Built and operated by Daniel Moreno. Between 2026-09-25 and 2026-12-03 it closed 200 tasks and made 54 deliveries across 17 projects. The system is private; this repository is its showcase. It also prepared the public version of [Crewtrail](https://github.com/DemFlax/crewtrail) ([live demo](https://crewtrail-demo.web.app)), an operations platform for tour companies, and keeps extending it.

## The problem

Coding agents report success. Sometimes the tests that passed are tests the agent wrote or edited itself. Sometimes the summary describes code that is not in the diff. Sometimes the tests pass and the work is still wrong.

IA_LAB's own log puts a number on the last case: in **308 of 456 review rounds**, code that had already passed its acceptance tests was sent back with defects by a reviewer from another provider.

## How IA_LAB handles it

- **Interview before code.** An orchestrator (Claude Opus 5.5 in Claude Code) reads the request, researches, asks only what it cannot deduce, and writes the specification, the task plan and the acceptance tests. The human approves once; that approval is the permission for everything that follows.
- **Sealed tests.** Acceptance tests are written before any code and sealed with sha256. A program runs them in a sandbox with no model involved. If a sealed file changes, the result is "exam modified" and no test counts.
- **A reviewer from another provider.** GPT-6 (Codex CLI) builds; Claude Opus reviews against the specification, the tests and the real git diff, never against the builder's summary.
- **A program arbitrates.** The reviewer marks each defect with a class from a closed list. When builder and reviewer do not converge, a program decides from those marks: retry, accept with known limits, or hand the decision to the human.
- **The loop is a program.** A state machine over an append-only attempt log decides the next step, picks the model by difficulty and remaining quota, and closes a task only with green tests and an accepted review. No model keeps the count.

## Architecture

Blue is an AI model. Slate is a deterministic program. Amber is the human.

```mermaid
flowchart LR
    H(["HUMAN<br/>brings the request<br/>approves the spec once<br/>tests the beta"]):::human

    subgraph ORCH["ORCHESTRATOR · Claude Code<br/>Claude Opus 5.5, high effort · Anthropic"]
        direction TB
        O1["Main session<br/>interview and decisions<br/>with the human"]:::ai
        O2["6 phase subagents,<br/>a fresh context each<br/>research · specification<br/>task judge · delivery<br/>code recon · UI study"]:::ai
        O1 --> O2
    end

    subgraph CTRL["CONTROL PLANE<br/>Python and Bash programs · no model involved"]
        direction TB
        P1["1 · Seal<br/>sha256 of every acceptance test"]:::prog
        P2["2 · Task loop and model router<br/>state machine over an append-only attempt log"]:::prog
        P3["3 · Test runner<br/>sealed tests, in a sandbox"]:::prog
        P4["4 · Arbiter<br/>decides by defect class"]:::prog
        P5["5 · Close, deliver, lessons<br/>only with green tests and an accepted review"]:::prog
        G["Guardrails on every agent run<br/>sandbox · write-blocking hooks · pinned CLI versions<br/>per-job quota cap · secret scan · Telegram alerts"]:::prog
        P1 --> P2 --> P3 --> P4 --> P5
        P5 ~~~ G
    end

    subgraph BUILD["BUILDER · Codex CLI · OpenAI"]
        direction TB
        B1["GPT-6 Luna · simple tasks"]:::ai
        B2["GPT-6 Sol · normal and hard tasks"]:::ai
        B3["Out of quota: Claude Sonnet 5,<br/>then Gemini 3.8 Flash"]:::ai
        B1 ~~~ B2 ~~~ B3
    end

    subgraph REV["REVIEWER · Claude Code · Anthropic"]
        R1["Claude Opus 5.5, medium effort<br/>reads the spec, the tests and the real git diff,<br/>never the builder's summary"]:::ai
    end

    H --> ORCH
    ORCH -- "spec, plan,<br/>acceptance tests,<br/>task briefs" --> CTRL
    CTRL <-- "brief and model out,<br/>code back" --> BUILD
    CTRL <-- "spec, tests and diff out,<br/>verdict and classified defects back" --> REV

    classDef ai fill:#38bdf8,stroke:#0284c7,color:#0f172a,stroke-width:1px
    classDef prog fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1px
    classDef human fill:#fbbf24,stroke:#b45309,color:#0f172a,stroke-width:1px
```

Exports: [PNG](assets/architecture.png) · [SVG](assets/architecture.svg)

| Role | Runs on | Provider |
|---|---|---|
| Orchestrator and its 6 phase subagents | Claude Opus 5.5, high effort, in Claude Code | Anthropic |
| Builder | GPT-6 Sol (normal and hard tasks) or GPT-6 Luna (simple tasks), in Codex CLI | OpenAI |
| Reviewer | Claude Opus 5.5, medium effort, limited to reading files and inspecting git | Anthropic |
| Fallback builders when the main one is out of quota | Claude Sonnet 5, then Gemini 3.8 Flash | Anthropic, Google |
| Seal, task loop, model router, test runner, arbiter, closing, delivery, lessons, alerts | Python and Bash, no model | none |

## Flow of a job

```mermaid
flowchart TB
    subgraph PRE["BEFORE ANY CODE"]
        direction LR
        A(["Vague client<br/>request"]):::human
        B["Interview and research<br/>asks only what it<br/>cannot deduce"]:::ai
        C["Specification, task plan,<br/>acceptance criteria,<br/>quota cap"]:::ai
        D(["Human approval<br/>the approved plan<br/>is the permission"]):::human
        E["Acceptance tests and<br/>task briefs written"]:::ai
        F["Tests sealed<br/>sha256"]:::prog
        A --> B --> C --> D -- "approved" --> E --> F
        D -. "changes" .-> C
    end

    subgraph LOOP["TASK LOOP · run by a program, one task at a time"]
        direction TB
        G["Pick the builder model<br/>difficulty · attempt number · live quota"]:::prog
        I["Build"]:::ai
        J["Run the sealed tests in a sandbox"]:::prog
        K["Review<br/>spec + tests + real diff"]:::ai
        L["Arbiter<br/>decides by defect class"]:::prog
        N(["Human decides<br/>security, personal data or cost,<br/>or the 6-attempt cap"]):::human
        M["Close the task<br/>table row · commit"]:::prog
        G --> I --> J
        J -- "fail · up to 6 attempts,<br/>stronger model after 3" --> G
        J -- "pass" --> K
        K -- "accepted" --> M
        K -- "defects" --> G
        K -- "defects twice,<br/>or attempt 6" --> L
        L -- "important: retry" --> G
        L -- "only minor, tests green:<br/>accept with known limits" --> M
        L -- "not the program's call" --> N
        N --> G
        M -- "next task" --> G
    end

    subgraph POST["AFTER THE LAST TASK"]
        direction LR
        O["Delivery<br/>docs check · instructions<br/>known limits listed"]:::prog
        Q["Final review<br/>lessons proposed"]:::ai
        R["Rule lists updated<br/>by a program, after an<br/>independent review"]:::prog
        P(["Human tests<br/>the beta"]):::human
        O --> Q --> R --> P
    end

    PRE --> LOOP
    LOOP -- "all tasks closed" --> POST

    classDef ai fill:#38bdf8,stroke:#0284c7,color:#0f172a,stroke-width:1px
    classDef prog fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1px
    classDef human fill:#fbbf24,stroke:#b45309,color:#0f172a,stroke-width:1px
```

Exports: [PNG](assets/flow.png) · [SVG](assets/flow.svg)

After approval the system works alone and stops only for reasons on a closed list, such as a product decision about security, personal data or cost, a red line (secrets found, a modified exam), the quota cap of the job, the cap of 6 attempts, or the beta being ready. Each stop sends a fixed-text Telegram alert that carries no client data.

[`example/`](example/) walks through one small invented job with every file: request, interview, specification, sealed tests, task brief, a review with a defect, the fix and the row in the task table.

## Engineering decisions

**1. Different providers build and review.** The reviewer works from the specification, the tests and the repository, and reads the diff itself. The builder's summary is not what gets reviewed. One documented exception: when the Claude Sonnet fallback builds, the Claude reviewer runs in a reinforced mode.

**2. Tests are sealed before the builder starts.** An agent that can edit the exam can pass any exam. The seal covers every file in the test folder and the test manifest, and it is checked before the run and again after each test. The test folder is mounted read-only during the run and Python bytecode is redirected, so a planted `.pyc` cannot stand in for a sealed test. Code: [`excerpts/01_seal_tests.py`](excerpts/01_seal_tests.py).

**3. A program arbitrates, not a model and not the orchestrator.** An early version sent every disagreement to the human. Nine days later it was replaced: the reviewer marks each defect (important, minor, product), and a program decides from the marks and never from free text. A review whose defect lines carry no valid mark does not count as a verdict, and the round is repeated. Result so far: 85 of 141 arbitrations were settled by the program.

**4. The loop is a state machine, not a conversation.** Early on, the orchestrator model drove each task, and its most expensive session reached 577,000 tokens of context. Phase work moved to subagents with a fresh context each, and the per-task loop moved to a program that reads the attempt log and prints the next action. Rules are enforced in code, not in instructions. Closing gate: [`excerpts/02_close_task_gate.py`](excerpts/02_close_task_gate.py).

**5. Models are routed by difficulty and by quota, from one file.** Simple tasks go to the smaller model, normal and hard ones to the larger. Three failed attempts escalate; six stop the task. When the main builder runs out of quota the router falls back to Claude Sonnet, if Claude's week is under half used, and then to Gemini for bounded tasks. Each job has its own quota cap, maximum effort levels are forbidden, and the system never buys credits. Config: [`excerpts/03_model_routing.jsonc`](excerpts/03_model_routing.jsonc).

**6. Lessons are applied by a program.** After each delivery the orchestrator writes what the interview missed and proposes rule changes. The rule lists that feed future task briefs are short and capped (5 common rules, 8 per project type), and only a program writes them, after an independent reviewer accepts the proposal. The orchestrator's write tools are denied on those folders.

**7. Guardrails are locks, not notices.** Agents run in a sandbox scoped to the project folder. Hooks block writes and commands before they run ([`excerpts/04_write_lock_hook.py`](excerpts/04_write_lock_hook.py)). Launchers refuse to start if the CLI version is not the pinned one, and a run stops if a different model answered. A task does not close if a secrets file would enter git, and gitleaks scans adopted and exported code.

## Numbers

![IA_LAB in numbers](assets/metricas.png)

| | |
|---|---:|
| Tasks closed | 200 |
| Deliveries (17 new jobs, 37 changes on delivered jobs) | 54 |
| Projects | 17 |
| Kinds of work | web, desktop, trading, continuing existing code, audit |
| Review rounds / returned with defects | 456 / 308 |
| Builder runs: GPT-6 Sol / GPT-6 Luna / Claude Sonnet 5 / Gemini 3.8 Flash | 418 / 63 / 59 / 8 |
| Arbitrations / settled by the program | 141 / 85 |
| Orchestration code | 78,873 lines in 33 Python and Bash programs |
| Self-check, no AI, run before every commit to the system | 500+ checks (1,247 check calls in the code) |

Every figure is an aggregate computed by [`scripts/metricas.py`](scripts/metricas.py) from the private tracking tables, whose rows are written by programs. Full breakdown: [`metrics.md`](metrics.md). The first-pass approval rate is deliberately not published.

## What I would do differently

- **Split the core earlier.** The control plane is mostly one Python file of about 41,000 lines that grew one numbered decision at a time. A duplicated function name once silently replaced another and stopped two jobs at their first task. The fix was the self-check; modules with unit tests from the first week would have been cheaper.
- **Start with the state machine.** The model-free loop arrived after the model-driven one had already shown its cost in context. I would write the attempt log and the next-step function first and add agents around them.
- **Classify defects from day one.** Arbitration only became automatic once every defect carried a class. Free-text reviews cannot be routed by a program.
- **Separate reference from history.** The operating guide is a single file of about 17,000 lines that mixes how things work with why each change was made.
- **Measure cost in one unit.** The system runs on subscription plans, so it meters weekly quota points and tokens rather than money. That is enough to cap a job, and not enough to compare jobs cleanly.

## Stack

| Layer | What |
|---|---|
| Orchestrator | Claude Code with Claude Opus 5.5: project subagents, skills, permission rules, PreToolUse and SubagentStop hooks |
| Builder | Codex CLI with GPT-6 Sol and GPT-6 Luna; fallbacks Claude Sonnet 5 and Gemini 3.8 Flash |
| Reviewer | Claude Code with Claude Opus 5.5, limited to reading files and inspecting git |
| Control plane | Python 3 (standard library) and Bash; all state in CSV, JSON and Markdown files under git |
| Isolation | Codex sandbox, bubblewrap, Anthropic sandbox-runtime, pinned CLI versions |
| Checks | sha256 seals, gitleaks, osv-scanner, Playwright with headless Chromium and axe-core for web acceptance tests |
| Alerts | Telegram Bot API |
| Platform | Linux on WSL2, git and private GitHub repositories |

## In this repository

| Path | Content |
|---|---|
| [`metrics.md`](metrics.md), [`scripts/metricas.py`](scripts/metricas.py) | The figures and the script that computes them |
| [`example/`](example/) | One invented job from request to closed task, with a runnable seal check |
| [`excerpts/`](excerpts/) | Four short pieces of the real code, each with a note on what it shows |
| [`assets/`](assets/) | Diagrams (Mermaid, PNG, SVG), the metrics card and three 1200x627 images |
| [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md) | Script for recording a 90-second demo |

## About this repository

IA_LAB itself is a private repository: it holds client requests, specifications and project code. Nothing here is copied from it except the four excerpts in `excerpts/`, which contain no client data. The example job is invented. Model names and versions are the ones the system was running in the period measured.
