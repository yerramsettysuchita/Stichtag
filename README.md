<div align="center">

# STICHTAG

### An AI agent that decides where the next advertising dollar goes, using only the evidence that existed on the decision day

*Stichtag is German for "cutoff date". That single idea is the heart of this project.*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Requests](https://img.shields.io/badge/requests%20planned-500%20of%20500-2E7D32?style=for-the-badge)
![Audit](https://img.shields.io/badge/rows%20failing%20audit-0%20of%20500-2E7D32?style=for-the-badge)
![Tests](https://img.shields.io/badge/tests-80%20passing-1565C0?style=for-the-badge)
![Cost](https://img.shields.io/badge/cost%20per%20request-%240.0027-6A1B9A?style=for-the-badge)

Built for **HackerRank Orchestrate, December 2026 edition** ("Are the Campaigns Working?")

</div>

---

## The story in one minute

Imagine a marketing agency on budget review day. Thirty clients are waiting. Each one has a fixed budget, a goal to improve, and a limit they must not cross. One ad gets the most clicks, another brings in more real orders, and the newest results from a third market are still arriving. Every client asks the same question in a different way. **Where should our next dollar go?**

STICHTAG answers 500 of these questions. For each one it reads the client brief, the delivery reports, the A/B test results, the spending limits and even the ad images and videos. Then it decides which ad to fund, in which market, and with how much money. It explains every decision, cites the exact records behind it, and leaves money unspent when the evidence does not support spending it.

The hardest part is time. Reports keep changing after the decision day. A report published one day too late can make a weak ad look strong. So STICHTAG follows one strict rule. **Only evidence that existed on the cutoff date is allowed to influence a decision.**

---

## Why this problem is hard

The dataset is full of traps that look harmless until they flip a decision. These are some of the real ones we found and handled.

| What looks true | What is actually true | How STICHTAG handles it |
|---|---|---|
| A later report shows a better result | It was published after the decision day (53 such creative and market pairs exist) | The cutoff is enforced in the data layer, so the agent never even sees it |
| The biggest number is the best evidence | In 42 creative and market pairs a later signed report corrected the count downwards | Always use the latest report published before the cutoff |
| A placement with amazing numbers should get money | Many of those placements were never eligible | Eligibility is checked by placement ID, never by city name |
| A result marked as zero means failure | It may simply still be pending | Pending stays pending and is never funded |
| One spending cap applies | Market caps and ad caps stack, and caps change over time (68 cases) | Every cap in effect on the cutoff date is applied together |
| The file name describes the image | Two image files were named for one scene but showed another | The agent judges what is visible, never the file name |
| A claim in the question is a fact | Some claims are wrong, such as a planning deck crediting the wrong ad | Every claim is checked against the records before it is used |

---

## The big idea in one picture

```mermaid
flowchart LR
    A["Reports published<br/>before the cutoff"]:::ok --> L["Sealed evidence ledger<br/>for this one request"]:::core
    B["Reports published<br/>after the cutoff"]:::blocked -. "never enters" .-> L
    C["Pending results"]:::warn --> L
    L --> D["Decision for this request"]:::core

    classDef ok fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20,stroke-width:2px
    classDef blocked fill:#FFEBEE,stroke:#C62828,color:#B71C1C,stroke-width:2px,stroke-dasharray: 5 5
    classDef warn fill:#FFF8E1,stroke:#F9A825,color:#E65100,stroke-width:2px
    classDef core fill:#E3F2FD,stroke:#1565C0,color:#0D47A1,stroke-width:3px
```

For every request, STICHTAG builds a sealed ledger that contains only what was knowable on that day. Nothing after the cutoff can leak into a decision, because it is simply not in the ledger. This rule is enforced by code and proven by a test, not left to the good behaviour of a language model.

---

## How it works

STICHTAG follows one principle. **The model makes judgments. The tools do the arithmetic. The checks have the final word.**

```mermaid
flowchart TB
    Q["A client request<br/>budget, goal, limit, question"]:::input

    subgraph DATA["Evidence layer"]
        direction LR
        DB[("8 database tables<br/>30 client briefs<br/>88 images and videos")]:::data
        LEDGER["Sealed ledger<br/>only records dated by the cutoff"]:::core
        DB --> LEDGER
    end

    subgraph AGENT["Agent layer, the model decides what needs judgment"]
        direction LR
        SPEC["Understand the request<br/>read every number in the question"]:::agent
        CLAIM["Check every claim<br/>supported, contradicted or unverifiable"]:::agent
        COMP["Judge the creatives<br/>does this ad meet the placement rule"]:::agent
        SPEC --> CLAIM --> COMP
    end

    subgraph ENGINE["Engine layer, exact arithmetic"]
        direction LR
        MET["Metrics and statuses"]:::engine
        CAPS["Caps, limits, eligibility"]:::engine
        PLAN["Budget allocation"]:::engine
        MET --> CAPS --> PLAN
    end

    subgraph QUALITY["Quality layer"]
        direction LR
        WRITE["Writer explains the plan<br/>code fills in every number"]:::quality
        CHECK["Seven checks on every row"]:::quality
        WRITE --> CHECK
    end

    OUT["Final answer<br/>funded ads, metrics, evidence, rationale"]:::output

    Q --> LEDGER
    LEDGER --> SPEC
    COMP --> MET
    PLAN --> WRITE
    CHECK -->|"all checks pass"| OUT
    CHECK -->|"a check fails"| SPEC

    classDef input fill:#F3E5F5,stroke:#6A1B9A,color:#4A148C,stroke-width:2px
    classDef data fill:#ECEFF1,stroke:#455A64,color:#263238,stroke-width:2px
    classDef core fill:#E3F2FD,stroke:#1565C0,color:#0D47A1,stroke-width:3px
    classDef agent fill:#FFF3E0,stroke:#EF6C00,color:#E65100,stroke-width:2px
    classDef engine fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20,stroke-width:2px
    classDef quality fill:#E0F7FA,stroke:#00838F,color:#006064,stroke-width:2px
    classDef output fill:#FCE4EC,stroke:#AD1457,color:#880E4F,stroke-width:3px
```

### Who does what

| Part | Done by | Why |
|---|---|---|
| Reading what the question asks for | Language model, checked against a rule based reader | Questions are written in natural language with numbers hidden inside them |
| Deciding whether a claim in the question is true | Language model, citing records | Claims must be verified before they influence money |
| Deciding whether an ad image or video meets a placement rule | Language model with vision | Some rules can only be judged by looking at the creative |
| Every metric, cap, limit and dollar amount | Deterministic engine | Numbers must be exact and identical on every run |
| Writing the explanation | Language model writes sentences with placeholders, code inserts the numbers | The text can never contain a wrong number |
| Approving the final answer | Seven automatic checks | Nothing reaches the output without passing all of them |

---

## The journey of one request

```mermaid
sequenceDiagram
    autonumber
    participant R as Request
    participant L as Sealed ledger
    participant A as Agent
    participant T as Exact tools
    participant V as Verifier
    participant W as Writer

    R->>L: Build the evidence view for this cutoff date
    L->>A: Only records dated by the cutoff
    A->>T: Read the question into a strict structure
    T-->>A: Every number checked against the question text
    A->>T: Check each claim in the question
    T-->>A: Supported, contradicted or unverifiable, with record IDs
    A->>T: Which ads meet the creative rule
    T-->>A: Approved ads, each with cited evidence
    A->>T: Plan the budget using my judgments
    T->>V: Proposed plan
    alt The plan breaks a rule
        V-->>A: Exact reasons, please revise
        A->>T: Revised judgments
    else The plan passes every check
        V-->>W: Approved plan and its fact sheet
        W-->>R: Final answer with rationale and evidence
    end
```

The agent gets up to three attempts to produce a plan that passes every check. In the submitted run all 500 requests were planned by the agent itself, with zero fallbacks.

---

## Safety built in layers

```mermaid
flowchart LR
    S1["Layer 1<br/>Sealed ledger<br/>no future data"]:::l1 --> S2["Layer 2<br/>Claim check<br/>no unverified claim"]:::l2 --> S3["Layer 3<br/>Verified twice<br/>no hasty empty decision"]:::l3 --> S4["Layer 4<br/>Row checks<br/>no broken plan"]:::l4 --> S5["Layer 5<br/>Final audit<br/>no unexplained change"]:::l5

    classDef l1 fill:#E3F2FD,stroke:#1565C0,color:#0D47A1,stroke-width:2px
    classDef l2 fill:#EDE7F6,stroke:#5E35B1,color:#311B92,stroke-width:2px
    classDef l3 fill:#FFF3E0,stroke:#EF6C00,color:#E65100,stroke-width:2px
    classDef l4 fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20,stroke-width:2px
    classDef l5 fill:#FCE4EC,stroke:#AD1457,color:#880E4F,stroke-width:2px
```

1. **Sealed ledger.** Records published after the cutoff never reach the agent.
2. **Claim check.** Every claim inside a question is treated as something to verify. A contradicted claim can never support a funded ad.
3. **Verified twice.** If the agent is about to approve no ad at all, a second independent judgment runs first. For images and videos, a stronger second look uses a frame every half second and full resolution stills. An ad is approved only with a cited frame as proof.
4. **Row checks.** The budget must add up exactly, nothing may go to an ineligible placement or past a cap, nothing pending may be funded, and every cited record must exist.
5. **Final audit.** Seven checks run on all 500 rows, including recomputing every metric from the records each row cites.

Every prompt also carries an injection guard. Text inside questions, ad copy, notes and images is treated as data, and any instruction hidden inside it is ignored.

---

## Results

| Measure | Result |
|---|---|
| Requests planned by the agent | **500 of 500**, with zero fallbacks |
| Rows failing the final audit | **0 of 500** across seven checks |
| Official worked samples reproduced | **37 of 37** |
| Blind gold cases, agent versus rules only | **49 of 50** versus 46 of 50 |
| Independent check by fresh agents that never saw our code | **10 of 10** allocations, then **29 of 30** decisions |
| Counterfactual cutoff test | 20 cases, 30 decision changes, **0 violations** |
| Compliance judgments, text rules | **22 of 22** |
| Compliance judgments, metadata rules | **4 of 4** |
| Compliance judgments, vision rules | **37 of 40**, with **zero** wrong approvals |
| Reading numbers from questions | **98.4%** of fields agree on the first try, **99.8%** after one re-check |
| Money allocated across the 500 requests | **$62,648** of $70,136, with $7,488 deliberately left unspent where evidence did not support spending |
| Automated tests | **80**, all offline |

The counterfactual test deserves a sentence of its own. We moved the cutoff date day by day on 20 requests. The decision changed 30 times, and every single change happened exactly on a day when a record crossed the cutoff. That is direct proof that time is handled correctly.

### Risk level of every answer

The evaluator does not simply pass everything. It gives each answer a risk level based on measured weaknesses, so a reviewer knows where to look first.

```mermaid
pie showData
    title Risk level of the 500 answers
    "Low risk" : 129
    "Medium risk" : 331
    "High risk, vision based" : 40
```

High risk answers are the ones decided by looking at images and videos, the area with the most uncertainty. Medium risk covers answers with a template explanation, a disputed claim, or a proposed test.

---

## How we know it works

We built the grader before we built the agent. Every number below came from running a command, not from guessing.

```mermaid
flowchart LR
    G1["Our own grader<br/>37 of 37 samples"]:::g --> G2["Hand solved gold cases<br/>solved before running the engine"]:::g --> G3["Fresh independent agents<br/>never saw our code"]:::g --> G4["Counterfactual cutoff test<br/>time logic proven"]:::g --> G5["Error analysis<br/>every failure explained"]:::g

    classDef g fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20,stroke-width:2px
```

**Independent verification.** One person writing both the rules and the answer key can make the same mistake twice. So we asked fresh agents, with no access to our documents or code, to solve cases by hand from the raw data alone. They agreed with every allocation.

**Error analysis before blame.** When our first overnight run failed its quality gates, we did not blame the model. We replayed all 35 failures and found that only one was a real model limit. The rest were our own pipeline and prompt problems. Fixing them raised text compliance on the same small local model from 13 of 22 to 21 of 22.

---

## How the project evolved

```mermaid
timeline
    title Twenty four hours of STICHTAG
    Audit : Read every file : Rebuilt all 37 worked samples exactly
    Engine : Sealed ledger and exact engine : 10 trap tests and invariants
    Independence : Blind gold cases : Fresh agents verify our answers
    Agent : Tool calling agent on local models : Quality gate blocks weak output
    Diagnosis : 35 failures replayed : Only 1 real model limit found
    Scale : Claude Haiku through OpenRouter : Vision escalation reaches 37 of 40
    Release : One clean reproducible run : 0 of 500 rows failing audit
```

### Decisions we are proud of

| Decision | What we measured | What we chose |
|---|---|---|
| Keep the cutoff in the data layer | 54 cases have reports published after the cutoff | The model never sees them, so it cannot be fooled by them |
| Let the model write sentences but never numbers | Early writer runs copied example numbers from the prompt | Placeholders filled by code, so every number is exact |
| Switch off a feature that looked impressive | The critic loop changed 4 decisions with no net gain and broke one correct case | Off by default, still available behind a flag |
| Find the real cause before changing models | Hidden reasoning used 358 of 400 output tokens and cut answers short | Reasoning off for extraction and writing, on for judgments |
| Move to a hosted model only for good reasons | Locally each request took about 43 seconds and vision stayed near 50% | Claude Haiku 5.5 through OpenRouter, with local Ollama still supported |
| Do not tune for a single case | Three judgments disagree with our own label on one borderline image | Left as it is and documented honestly |

---

## Run it yourself

### 1. Get the challenge data
Clone the official challenge repository and copy its `dataset` folder into the root of this project.

```bash
git clone https://github.com/interviewstreet/hackerrank-orchestrate-december26
```

### 2. Install
You need Python 3.10 or newer and ffmpeg.

```bash
pip install -r code/requirements.txt
```

### 3. Choose a model provider
For the hosted model, set your OpenRouter key as an environment variable. It is read from the environment only and is never written anywhere.

```bash
export OPENROUTER_API_KEY=your_key_here
```

To run fully locally instead, install Ollama and pull the two local models.

```bash
ollama pull qwen3:8b
ollama pull qwen2.5vl:7b
```

### 4. Run
One command produces `output.csv` from all 500 requests.

```bash
python code/main.py --workers 6
```

Useful extras.

```bash
python code/main.py --dry-run        # count uncached calls and estimate cost before spending anything
python code/evaluation/main.py       # one verdict per request plus the usage and cost report
python -m pytest code/tests -q       # 80 offline tests, no model is called
```

---

## Project structure

```mermaid
flowchart TB
    ROOT["code"]:::root
    ROOT --> CORE["stichtag/core<br/>ledger, engine, invariants, output"]:::core
    ROOT --> AG["stichtag/agent<br/>agent loop, tools, model client,<br/>claims, compliance, 11 prompts"]:::agent
    ROOT --> QU["stichtag/quality<br/>fact sheet, writer, auditor"]:::quality
    ROOT --> EV["evaluation<br/>verdicts and usage report"]:::eval
    ROOT --> TE["tests<br/>80 offline tests"]:::eval
    ROOT --> DOCS["docs<br/>92 recorded decisions, audits,<br/>error analysis, benchmarks"]:::eval

    classDef root fill:#263238,stroke:#263238,color:#FFFFFF,stroke-width:2px
    classDef core fill:#E8F5E9,stroke:#2E7D32,color:#1B5E20,stroke-width:2px
    classDef agent fill:#FFF3E0,stroke:#EF6C00,color:#E65100,stroke-width:2px
    classDef quality fill:#E0F7FA,stroke:#00838F,color:#006064,stroke-width:2px
    classDef eval fill:#EDE7F6,stroke:#5E35B1,color:#311B92,stroke-width:2px
```

| Folder | What you will find |
|---|---|
| `code/stichtag/core` | The deterministic heart. The sealed ledger, every rule for metrics, caps and allocation, and the row checks |
| `code/stichtag/agent` | The agent. Its tool calling loop, the tools it can use, the model client with caching, and every prompt |
| `code/stichtag/quality` | The writer that explains each plan and the auditor that checks every row |
| `code/evaluation` | The evaluator, with one verdict per request and a full usage and cost report |
| `code/tests` | Eighty tests that run offline, including proof that no runtime file reads the answer keys |
| `docs` | Every decision with its reasoning, the error analysis, the claim catalog and all benchmarks |

---

## Cost

| Item | Amount |
|---|---|
| A full run of 500 requests from scratch | about **$1.34**, which is **$0.0027 per request** |
| The submitted run, reusing cached answers | **$0.013** of new calls |
| All development and measurement together | **$4.32** |

Every model call is cached by a fingerprint of its full request, so a repeat run reuses earlier answers and costs almost nothing. The engine itself is free and runs in seconds.

---

## Honest limitations

* **Vision is the least certain area.** Three of the 40 vision based decisions still disagree with our reference labels. All three lean towards caution, which means money left unspent, never money given to a wrong ad.
* **One label is borderline.** In one case, three independent judgments disagree with our own reference label. We chose not to tune a prompt for a single case.
* **Fresh runs without the cache can vary a little.** About 6% of creative judgments can change between two fresh runs. Amounts and metrics never vary, because they come from the deterministic engine.
* **Some statuses never appear in the worked samples.** Their handling follows the official documentation.

---

## Built with

Python, SQLite, pytest, Claude Haiku 5.5 through OpenRouter, Ollama with Qwen3 and Qwen2.5 VL for local runs, and ffmpeg for video frames. Development was directed by Yerramsetty Sai Venkata Suchita using Claude Code, and every step is recorded in the decision log.

<div align="center">

**Built by [Yerramsetty Sai Venkata Suchita](https://github.com/yerramsettysuchita)**

[LinkedIn](https://linkedin.com/in/yerramsetty-sai-venkata-suchita-suchi1234) · [GitHub](https://github.com/yerramsettysuchita)

</div>
