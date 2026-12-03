# Engineer start

Use this when you are choosing a use case and turning it into a build. The spec is the contract. The taxonomy is the map. This page is the sequence.

## Thirty minutes, in order

1. Read [SPEC.md](SPEC.md) sections Concepts, Dossier contract, Patterns, and Domain rules.
2. Pick an industry in [TAXONOMY.md](TAXONOMY.md). Stay inside one sector. A dossier that spans clinical care and payer ops is two dossiers.
3. Take the sector’s first job unless you already have a design partner with a different trigger. The first job is the one with a clear system of record and a human gate.
4. Copy [templates/use-case.md](../templates/use-case.md) and fill the front matter before you write prompts or choose a vector store.
5. Write the week-one slice last, after the boundary and the eval exist. The slice gets smaller once those are honest.

## How to choose when several jobs look good

Prefer the job that has all four:

- A trigger you can replay from a file (ticket, PDF, event, filing).
- A decision with a correct shape (a class, an extracted span, a cited memo, a ranked option a person accepts).
- A human gate on anything that notifies a customer, moves money, changes a medical record, or files a legal conclusion.
- A demo dataset you can commit or generate without a production credential.

Leave jobs that need a live broker, a production EHR, or a payment processor for a later dossier. Link them in `related` once the first dossier exists.

## Fill the dossier in this order

The order is the design. Skipping ahead produces a chatbot with tools and no eval.

1. **Job.** Name the actor, the trigger, the frequency, and `done_when`. `done_when` is a change in their work product.
2. **Boundary.** `out_of_scope` is part of the design. Include the ambitious version stakeholders will request.
3. **Reads, writes, human gates.** An empty `writes` list means the agent produces a draft. That is a complete product.
4. **Topology.** Pick one primary pattern from the spec. Add roles only when a second role checks a different failure mode.
5. **Data.** Choose the demo dataset now. If you cannot name it, the use case is not ready to build.
6. **Prompt allow and forbid lists.** Forbid raw secrets, credentials, and the regulated identifiers the demo does not need.
7. **Refusals.** At least three intents the agent declines, written as user requests.
8. **Evaluation.** Eight to twelve cases is enough for a week-one demo. Each case needs an input, an expected shape, and the failure that matters.
9. **Week-one slice.** Cut to one user, one source, one decision, one command another engineer can run.

## Definition of done — dossier

A dossier can move from `draft` to `review` when:

- Front matter validates against [templates/use-case.schema.yaml](../templates/use-case.schema.yaml).
- `industry` and `sector` are slugs from the taxonomy.
- `patterns[0]` equals `topology.type`.
- `approver` is a role, or the string `none` only when `writes` is empty and the agent cannot send a message.
- `demo_dataset` names a concrete artifact.
- `evaluation.metrics` has at least two metrics, one of them about grounding or boundary compliance.
- `failure_that_blocks_demo` is specific.
- `week_one.non_goals` repeats the dangerous or expansive jobs from `out_of_scope`.
- Domain rules in the spec are satisfied for that industry.

A dossier can move to `ready` when a second engineer can implement the week-one slice from the file alone, without asking what the agent is allowed to do.

## Definition of done — week-one prototype

When implementation starts, the prototype is done when:

- The entrypoint runs on the demo dataset with secrets only in an uncommitted `.env`.
- The eval script prints each metric and whether `demo_bar` was met.
- A refusal case in the golden set is declined.
- A write or a send, if any exist, stops at the human gate in the dossier.
- The README in the prototype points back to the dossier id.

Match the runnable shape used by the 500-agents catalog once you are writing code: one folder, `agent.py` or a notebook, pinned `requirements.txt`, `.env.example`, and a short README. Keep the dossier as the design record. Do not let the README replace it.

Suggested prototype metadata, compatible with that catalog and extended for this studio:

```yaml
title: customer-support-resolve-or-escalate
dossier: content/use-cases/customer-support-resolve-or-escalate.md
language: python
framework: langgraph
industry: customer-service
sector: contact-center
difficulty: intermediate
llm: gpt-4o-mini
entrypoint: agent.py
requirements: requirements.txt
```

## Framework choice for the week-one slice

| You are building | Start with |
|---|---|
| A stateful flow with a gate, a retry, or a router | LangGraph |
| A small team of role prompts over documents | CrewAI |
| Tool calling and a short loop, one agent | Agno or the OpenAI Agents SDK |
| Cite-from-documents as the whole product | LlamaIndex |
| A second autonomous party, discovery, or an agent-to-agent handoff | uAgents, studied from the Fetch.ai innovation lab |
| Code that must critique and repair its own patch | AutoGen, after a single-agent reviewer exists |

Pick the Fetch.ai examples when `counterparty` is not `none`: a booking agent, a cart, a paid tool, or an agent registered for others to call. Industry stays the dossier’s home. The protocol is a facet.

## What to study in the source catalogs

Use them as evidence that a shape has been built, then come back to the dossier.

| Need | Where to look |
|---|---|
| A support, research, SQL, or review loop with a small entrypoint | `agents/` in 500-AI-Agents-Projects, especially the customer-support, stock-research, and code-review folders |
| Which framework a tutorial community uses for a pattern | The framework tables in that repo’s README |
| A one-line map of industries | AwesomeAIAgentUseCases |
| Agent-to-agent, MCP, payments, browser dry-runs, Agentverse | fetchai/innovation-lab-examples, by capability folder |

When a source repo demonstrates autonomous trading, clinical diagnosis, or offensive security, leave that behavior in the source. This studio’s first dossier for those industries is the narrower job in the taxonomy.
