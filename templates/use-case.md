---
id: industry-sector-job
title:
summary:
industry:
sector:
status: draft
difficulty: intermediate
sensitivity: internal
patterns: []
frameworks:
  recommended: langgraph
  also: []
actors:
  primary:
  approver:
job:
  trigger:
  frequency:
  current_workaround:
  done_when:
boundary:
  in_scope: []
  out_of_scope: []
  reads: []
  writes: []
  human_gates: []
topology:
  type:
  roles: []
  handoff:
data:
  systems_of_record: []
  demo_dataset:
  prompt_allowed: []
  prompt_forbidden: []
state:
  session: []
  case: []
  never_store: []
controls:
  refusals: []
  audit: []
  regulations: []
evaluation:
  golden_set:
  metrics: []
  baseline:
  failure_that_blocks_demo:
stack:
  week_one:
  production_direction:
  counterparty: none
references: []
week_one:
  user:
  source:
  decision:
  deliverable:
  non_goals: []
related: []
---

<!--
Copy this file to knowledge/use-cases/<id>.md when the dossier is real.
Delete this comment. Keep the front matter valid against templates/use-case.schema.yaml.
Write the body for a senior engineer who will implement the week-one slice.
Industry and sector slugs come from docs/02-industry-taxonomy.md.
Pattern slugs come from docs/01-product-spec-and-prd.md.
-->

# <title>

## Job

Who is blocked, how the work arrives, and what they do today. State `done_when` as something a reviewer can observe: a field on a ticket, a memo with citations, a structured brief a person accepts.

## Boundary

What the agent reads, what it may change, and which actions stop for a person. List the nearby jobs this dossier refuses, including the ones people will ask for in the first demo.

## Topology

Name each role, the input it receives, and the output it must produce. Describe the handoff in operational language: the critic rejects a draft that lacks a source span; the supervisor routes billing disputes to a human queue.

## Data and state

Name the system of record and the demo substitute. List fields that may enter the prompt and fields that must not. Say what survives a single run, what survives the case, and what is never written down.

## Controls

Refusals, the audit record, and the regulation or policy that forces the human gate. If `sensitivity` is `public`, say why no regime applies.

## Evaluation

Describe the golden set well enough that someone else can build it. For each metric, give the definition and the demo bar. Name the baseline (a single prompt with no tools, a keyword router, an analyst checklist). Name the one failure that means the demo is not shown.

## Week-one slice

One user, one source, one decision, one deliverable. The deliverable is a command or a notebook a second engineer can run on the demo dataset, plus the eval output.

## Stack

The week-one libraries, the entrypoint, and where this goes if it survives the demo. If a second party, a payment, or a remote tool is required, name it under `counterparty`. Otherwise leave `none`.

## References

For each upstream project, say which part to study. Leave their license and their claims attached to them. Do not treat a linked repo as an endorsement of a production deployment.
