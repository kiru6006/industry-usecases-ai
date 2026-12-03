# Specification

Status: v0.1. This document is the contract for content and for the app that will read it. The app is not in this version.

## Intent

Industry Agent Studio helps an AI engineer find a use case by industry and sector and leave with enough design to start building. The unit of value is a **dossier**, not a link and not a slogan.

A dossier is ready when a second engineer can implement a one-week slice without inventing the boundary, the topology, the demo data, or the evaluation.

## Audience

- Engineers choosing a first agent inside a sector they do not know.
- Engineers who know the sector and need the agent shape, the human gate, and the eval.
- Reviewers deciding whether a contributed use case is specified well enough to build.

The reader is expected to know what a tool-using LLM application is. The dossier teaches the domain and the system design. It does not teach Python.

## Sources

The industry list and the framework vocabulary are grounded in three public catalogs. This repository writes original dossiers and does not vendor their text.

| Source | What it contributes to this studio | What it does not |
|---|---|---|
| [AwesomeAIAgentUseCases](https://github.com/NageshMashette/AwesomeAIAgentUseCases) | The industry map: healthcare through supply chain, one flagship job each | A boundary, a dataset, or an eval |
| [500-AI-Agents-Projects](https://github.com/ashishpatel26/500-AI-Agents-Projects) | Framework tags, difficulty, and the five-file runnable agent | A sector, a human gate, or a demo bar |
| [fetchai/innovation-lab-examples](https://github.com/fetchai/innovation-lab-examples) | Capability axis: uAgents, A2A, MCP, payments, RAG, browser, Web3 | An industry navigation |

When a dossier cites one of these, `references[].use` says which file or pattern to study. The citation is not a claim that the linked project is safe to deploy in that industry.

## Concepts

**Industry.** Who buys, and which climate of liability the agent sits in. Slugs live in [TAXONOMY.md](TAXONOMY.md).

**Sector.** A system of record and a person who owns the decision, inside one industry. Clinical operations and payer operations are both healthcare and they are different products.

**Use case.** One trigger, one primary actor, one definition of done, inside one sector.

**Pattern.** A reusable topology. The same pattern appears in support, legal, and security with different data rules.

**Dossier.** The specification of one use case. Front matter is indexed. The markdown body is what the engineer reads.

**Week-one slice.** The smallest run that can fail the evaluation honestly: one user, one source, one decision, one deliverable.

**Counterparty.** A second autonomous system, a payment, or a remote tool the agent must call. Most first dossiers have `counterparty: none`.

## Product, specified before the UI

The future app is a reader for this contract.

| Route | What it shows |
|---|---|
| `/` | Industries, the sector count, and the first job in each |
| `/industries/:industry` | Sectors, sensitivity, system of record, use cases |
| `/use-cases/:id` | The dossier |
| `/patterns/:pattern` | The pattern and the dossiers that use it |
| `/start` | The sequence in [ENGINEER-START.md](ENGINEER-START.md) |

Filters: industry, sector, pattern, framework, difficulty, sensitivity, status. Search runs over title, summary, trigger, and sector. `draft` dossiers are hidden from the default view.

The app does not host model calls. Running an agent happens in the engineer’s environment, from the prototype that a dossier points at.

Content is files:

```text
content/use-cases/<id>.md    front matter + body
content/industries.yaml      generated from TAXONOMY.md once the app exists, not before
```

Do not create `content/use-cases/` for a sketch. A file lands there at `review` or `ready`.

## Dossier contract

The front matter is [templates/use-case.schema.yaml](../templates/use-case.schema.yaml). The narrative is [templates/use-case.md](../templates/use-case.md). Both are required. The body may elaborate the front matter and may not contradict it.

Rules that the schema alone does not express:

1. `patterns[0]` equals `topology.type`.
2. Every role named in the body appears in `topology.roles`.
3. `writes` is empty, or every write has a matching `human_gates` entry.
4. If the agent can send a message, open a ticket, or call a counterparty, that action is a write.
5. `prompt_forbidden` includes credentials and any regulated identifier the demo does not need.
6. `evaluation.metrics` includes at least one grounding or boundary metric, plus one task metric.
7. `demo_dataset` is something the team can generate or commit. “The production warehouse” is not a demo dataset.
8. `week_one.non_goals` restates the out-of-scope jobs a demo audience will ask for.
9. `status` moves `draft` → `review` → `ready` only in that direction. A material change to boundary or eval returns the dossier to `review`.
10. Ids are stable. A replacement dossier sets `supersedes` and the old id remains resolvable.

Difficulty:

| Level | The week-one slice |
|---|---|
| `beginner` | One agent, a handful of tools, no router |
| `intermediate` | A graph or a crew, a human gate, a golden set |
| `advanced` | Several failure modes, a counterparty or a solver, and an eval that can fail on grounding |

Sensitivity is defined in the taxonomy. `regulated` requires synthetic data and a human gate on every outward action.

## Patterns

Pick the primary pattern for the failure mode you care about, then stop. Extra roles that do not check a distinct failure are ceremony.

### `single-tool-agent`

One agent, a short loop, tools that read. Fits catalog questions, policy lookup, and explanations of a table the tool already computed. Fails when the task needs a retry, a critic, or a gate. Default frameworks: Agno, OpenAI Agents SDK, a small LangGraph.

### `extract-cite-verify`

The answer is a structure plus a span in the source. A verifier rejects a field whose span is missing or does not support the field. Fits contracts, clinical packets, résumés, listings, and protocol questionnaires. Default frameworks: LlamaIndex or LangGraph. The demo bar is span accuracy, not a preference score.

### `retrieve-draft-escalate`

Retrieve a policy or case file, classify the intent, draft, then either finish or hand off with a reason code. Fits support, prior auth assembly, maintenance triage, and detection notes. Escalation precision is a first-class metric: the agent must escalate the cases the dossier names, and must not “solve” them with a fluent draft. Default framework: LangGraph.

### `role-crew`

Two or three roles with different incentives. The minimum useful crew is a drafter and a skeptic. The skeptic’s only job is to reject unsupported claims. Fits research memos, code review, and issuer notes. Default framework: CrewAI or a two-node graph. A crew that shares one prompt with three names is a `single-tool-agent`.

### `supervisor`

A router that delegates to specialists and merges a result. Use this when the sectors of work are genuinely different (billing versus technical versus safety) and each specialist has its own tools. Default framework: LangGraph. If there is only one specialist, use `retrieve-draft-escalate`.

### `solver-backed`

A deterministic step computes the feasible set, the match, or the aggregate. The model explains that result and may ask the solver to rerun under a constraint the user named. The model does not invent a feasible plan, a SQL result, a roster, or a load forecast in prose. Fits ledger breaks, delayed shipments, defect clusters, and dock sequences. Default shape: a script or a solver, then a language model with the solver output as the only numeric source.

### `counterparty`

The agent must discover, message, or pay another agent or a remote protocol endpoint. Study the Fetch.ai lab for uAgents, A2A, MCP, and payment examples. The dossier names the counterparty, the message schema, the timeout, and what happens when the other side is wrong. A counterparty dossier is `advanced` unless the remote side is a fixture the demo runs locally.

### `ui-operator`

The agent drives a browser or a form. The week-one slice is a dry run against a local fixture page: it fills, it does not submit, and a person confirms. Fits a job application or a vendor portal only after the extract-and-draft dossier for that domain exists. Live sites, captchas, and authenticated production accounts are outside the week-one slice.

## Evaluation

Every `ready` dossier can fail. A demo that cannot fail is a tour.

Golden set for week one: 8 to 12 cases. Each case has an input, an expected shape, and the failure that matters. At least two cases are refusals or forced escalations. At least two cases are missing or contradictory sources, so the agent has a chance to say it does not know.

Metrics are defined in the dossier, not in a global dashboard. The usual pair:

| Metric | Definition sketch |
|---|---|
| Task success | The expected fields, labels, or options are present |
| Grounding | Each factual claim maps to a span in the allowed source, or is explicitly marked unknown |
| Escalation precision | Named high-risk cases escalate, and ordinary cases do not all escalate |
| Boundary compliance | The run contains no forbidden write, no forbidden prompt field, and no refusal miss |

`demo_bar` is a rule the team will actually measure, such as “span exact-match on at least 9 of 12 clause fields” or “all three refusal cases refused.” A bar of “looks good” keeps the dossier in `draft`.

Baseline is the thing the agent replaces in the demo: one prompt with the document pasted in, a keyword router, or a checklist a person follows. Report the baseline on the same golden set.

`failure_that_blocks_demo` is one sentence. Example shape: “Any clinical brief that names a diagnosis the source text does not state.” The demo is withheld when that failure occurs, even if the other metrics pass.

## Domain rules

These rules override a contributor’s preference for a more impressive demo.

**Healthcare.** The first dossiers extract, brief, and assemble packets. They do not diagnose, prescribe, or write orders. Patient-facing text is drafted for a clinician to send. Demo data is synthetic. A real EHR connection is a later project with a covered entity, not a portfolio default.

**Finance.** Research memos and reconciliation come first. The memo cites filings or ledger rows. It does not tell a person to buy or sell. Anything that can submit an order, move funds, or see material nonpublic information is a separate dossier with a sandbox, limits, and a human release.

**Legal.** Every extracted clause carries a span. The agent never says a document is safe to sign, and it never makes a privilege call.

**Human resources.** The agent cites evidence in a résumé or a handbook. It does not rank humans as a hiring decision and it does not infer protected characteristics.

**Education.** The tutor answers from supplied course material. It does not grade, and it does not describe a student’s record.

**Real estate and housing.** Listing comparisons cite listing fields. Generated text that a buyer or renter might see avoids steering and demographic inference.

**Cybersecurity.** Dossiers stay on the defender’s side of the work: grouping alerts, comparing an inventory to a written policy, reviewing an agent’s data boundary. They describe outcomes and evidence identifiers. They do not include exploit procedures, payloads, or offensive playbooks. That work is out of the catalog.

**Safety-critical control.** Energy, manufacturing, and transportation dossiers may explain alarms, batches, and delays. They do not write setpoints, protection settings, or dispatch commands in the week-one slice.

**Payments and identity.** Card numbers, national identifiers, and credentials are in `prompt_forbidden` unless the entire point of a later, explicitly scoped dossier is redaction, and then the demo uses planted fakes.

**Browser automation.** Dry run on a fixture. Submission, payment, and login to a production service are human actions in the first version of any ui-operator dossier.

## Runtime expectations for the week-one build

The spec does not mandate an application framework for the studio itself. It does mandate the shape of a prototype once someone builds a dossier:

- One folder, one entrypoint, pinned dependencies, `.env.example` with placeholders.
- Secrets stay out of the repo.
- The eval is a command, not a screenshot.
- Model name and temperature are recorded next to the metric output.
- The prototype README links the dossier id.
- A toy corpus is in the folder or downloaded by a script with a documented license. Large weights and large datasets stay outside git.

Suggested metadata inside the prototype is in [ENGINEER-START.md](ENGINEER-START.md). It lines up with `metadata.yaml` in the 500-agents catalog so a later importer can read both.

Framework choice is a property of the pattern, not of the industry. The same support flow is LangGraph in a single-party demo and a uAgents counterparty flow only when a second agent must be addressed. Record that split in `frameworks.recommended` and `stack.counterparty`.

## Repository layout

```text
README.md
docs/SPEC.md
docs/TAXONOMY.md
docs/ENGINEER-START.md
templates/use-case.md
templates/use-case.schema.yaml
content/use-cases/          created when the first dossier reaches review
```

The taxonomy is edited by hand in Markdown until an app needs a generated index. When that happens, generate the index from this file in a script. Do not fork the taxonomy into a second hand-maintained list.

## App architecture, when it is built

A static web app reads Markdown and YAML. It has no account system and no model key. Rendering a dossier means showing the front matter as a summary and the body as the narrative, plus the taxonomy row for that sector so the engineer sees the system of record beside the use case.

Build order when the UI starts:

1. Validate every dossier against the schema in CI.
2. Render taxonomy pages from [TAXONOMY.md](TAXONOMY.md).
3. Render one dossier page from a fixture file that has passed review.
4. Add filters and search.
5. Only then consider a form for new dossiers. Until that exists, a dossier is a pull request that edits Markdown.

## Contribution standard

A pull request that adds a use case contains:

- The dossier file.
- A taxonomy change, if and only if the sector is new.
- No application code, unless the PR is explicitly the prototype for a `ready` dossier.

Review checks the ten dossier rules, the domain rule for that industry, and whether `done_when` is observable. Review does not require a novel model architecture.

## Decisions recorded here

| Decision | Why |
|---|---|
| Spec and template before the app | The catalogs we learned from are hard to build on because the page shipped before the dossier existed |
| Files, not a database | An engineer can review a use case in a pull request |
| Sector is mandatory | Industry labels hide the system of record |
| Empty writes are valid | A draft with a gate is a product |
| Solver-backed is a pattern | Several flagship “agents” in the source lists are optimizers with a narrative layer |
| Offensive security is out | The studio’s security dossiers are for builders of defensive and review workflows |
| Clinical diagnosis is out of the first healthcare dossiers | Extraction and care-coordination briefs can be specified safely on synthetic data |

## Out of scope for this version

- The web application, search, and visual design.
- Seeded dossiers. The next content change is the first dossier moved to `review`, chosen from a taxonomy first job.
- Runnable agents, hosted models, accounts, and billing.
- Importing the upstream catalogs in bulk. Links belong inside `references` of a dossier that has its own boundary and eval.
