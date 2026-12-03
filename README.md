# Industry Agent Studio

A catalog of AI-agent use cases organized by industry and sector, written so an engineer can start building. Each use case is a dossier: the job, the system boundary, the agent topology, the data the model may see, the evaluation, and a one-week slice.

This repository is the specification and the dossier template. The browseable app comes after the content contract is stable.

## Read this first

| If you are… | Start here |
|---|---|
| Deciding what the product is | [docs/SPEC.md](docs/SPEC.md) |
| Choosing an industry and a sector | [docs/TAXONOMY.md](docs/TAXONOMY.md) |
| About to write or build a use case | [docs/ENGINEER-START.md](docs/ENGINEER-START.md) |
| Filling in a dossier | [templates/use-case.md](templates/use-case.md) and [templates/use-case.schema.yaml](templates/use-case.schema.yaml) |

## What this is modeled on

Three public catalogs shaped the map, and this repo does not copy them:

- [ashishpatel26/500-AI-Agents-Projects](https://github.com/ashishpatel26/500-AI-Agents-Projects) — industry rows, framework rows, and small runnable agents with `metadata.yaml`.
- [NageshMashette/AwesomeAIAgentUseCases](https://github.com/NageshMashette/AwesomeAIAgentUseCases) — one flagship use case for each of 18 industries.
- [fetchai/innovation-lab-examples](https://github.com/fetchai/innovation-lab-examples) — runnable agents grouped by capability: uAgents, agent-to-agent, MCP, payments, RAG, browser control, Web3.

Those pages answer “what exists.” A dossier answers “what to build first, what the agent is allowed to touch, and how you know the demo worked.”

## Layout

```text
docs/SPEC.md                  product and engineering contract
docs/TAXONOMY.md              industries, sectors, and the first job in each
docs/ENGINEER-START.md        how to pick, specify, and slice a build
templates/use-case.md         dossier you copy for every use case
templates/use-case.schema.yaml
```

Finished dossiers will live in `content/use-cases/<id>.md` once they meet the definition of done in the spec. Do not add that tree for a half-specified idea.

## Status

Spec and template only. No web app, no seeded dossiers, no runtime agents.
