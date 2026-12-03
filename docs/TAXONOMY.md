# Industry and sector taxonomy

An **industry** is a buyer and a regulatory climate. A **sector** is a system of record plus a person who owns the decision. A **use case** is one trigger inside one sector. Patterns are defined in [SPEC.md](SPEC.md) and reused across sectors.

Slugs in this file are the only legal values of `industry` and `sector` in a dossier.

Sensitivity classes:

| Class | Meaning for the demo |
|---|---|
| `public` | The corpus is already public. Still cite sources. |
| `internal` | Business data. Use a synthetic or scrubbed extract. |
| `confidential` | Strategy, pricing logic, unpublished financials, credentials. Synthetic only. |
| `regulated` | PHI, PCI, MNPI, student records, attorney-client material, or similar. Synthetic only, and a human gate on every outward action. |

The first job is the on-ramp for that sector. It is the dossier to write before any adjacent idea.

---

## Healthcare `healthcare`

Buyer: a provider operations lead or a clinical informatics lead. System of record: the EHR and the document store around it. Sensitivity: `regulated`. The agent drafts and extracts. A clinician accepts anything that could be read as a diagnosis, an order, or a patient-facing instruction.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `clinical-operations` | Turn a discharge packet into a follow-up brief: meds, appointments, open questions | Discharge PDF plus a synthetic FHIR-like JSON | `extract-cite-verify` | No diagnosis, no orders, no write to an EHR |
| `payer-operations` | Assemble a prior-auth packet from the chart excerpts the policy requires | Policy manual and synthetic chart excerpts | `retrieve-draft-escalate` | No auto-submit to a payer |
| `life-sciences` | Track which protocol sections a feasibility questionnaire actually answers | Protocol PDF | `extract-cite-verify` | No subject-level patient data |

## Finance `finance`

Buyer: a research lead, a controller, or a risk officer. Sensitivity: `confidential`, and `regulated` when the corpus can be material nonpublic information. Research and reconciliation come before any action that moves money.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `markets-research` | Write a sourced issuer memo from filings and a price snapshot | Public filings and a delayed quote | `role-crew` | No orders, no price targets presented as advice |
| `banking-operations` | Match a break between two ledger extracts and draft the explanation | Two synthetic CSVs | `solver-backed` | No posting to the general ledger |
| `insurance` | Pull the clauses a claim examiner needs for a coverage question | Policy PDF and a synthetic claim | `extract-cite-verify` | No coverage determination sent to a claimant |
| `wealth` | Explain a household’s allocation drift against an IPS | Synthetic positions and an investment policy statement | `retrieve-draft-escalate` | No trades and no client email |

Autonomous trading is a later dossier. It needs a broker sandbox, position limits, a kill switch, and a human release. It is not the on-ramp.

## Education `education`

Buyer: a faculty member or a student-success lead. Sensitivity: `regulated` when student records or graded work are in the corpus (FERPA-class). Content the school already published can be `public`.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `teaching` | Tutor against a known lesson, with the source passage attached | Course notes the instructor provided | `extract-cite-verify` | No grades, no claims about the student’s record |
| `student-success` | Draft an outreach note from an advisor’s case notes | Synthetic case notes | `retrieve-draft-escalate` | Advisor sends the note |
| `administration` | Answer staff questions from the catalog and the academic calendar | Public catalog | `single-tool-agent` | No policy exceptions granted by the agent |

## Customer service `customer-service`

Buyer: a support operations manager. System of record: the ticket platform and the policy knowledge base. Sensitivity: `internal`, rising to `regulated` if payment cards or health data appear in tickets. This is the best first production-shaped agent in the studio.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `contact-center` | Draft a reply or escalate, with the policy span attached | Policy markdown and synthetic tickets | `retrieve-draft-escalate` | Billing disputes, safety, and legal threats always escalate |
| `success` | Summarize an account’s open issues before a renewal call | Synthetic CRM export | `single-tool-agent` | No renewal terms offered |
| `trust-and-safety` | Classify a report and route it to the right queue | Synthetic reports and a policy | `retrieve-draft-escalate` | No automated user punishment |

## Retail `retail`

Buyer: a merchandising or store-operations lead. The company sells through physical stores, whether or not it also sells online. Sensitivity: `internal`. Demand and labor plans are `confidential`.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `merchandising` | Explain a SKU’s week: sales, stock, and the promo that was on | Synthetic POS and inventory | `solver-backed` | No purchase orders placed |
| `store-operations` | Turn a store walk’s notes into assigned tasks | Synthetic walk notes | `single-tool-agent` | No labor-schedule changes |
| `customer-experience` | Recommend a substitute when a shelf item is out | Catalog and store stock | `single-tool-agent` | No price changes |

## E-commerce `e-commerce`

Buyer: a digital merchandiser or a conversion lead. Distinct from retail: the session, the catalog, and the checkout are the system. Sensitivity: `internal`. Payment data is `regulated` and stays out of the prompt.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `catalog` | Answer “which SKU fits this constraint?” with the attribute it used | Product feed | `extract-cite-verify` | No invented attributes |
| `conversion` | Explain a dropped checkout step from session facts | Synthetic session log | `single-tool-agent` | No discounts issued |
| `marketplace` | Draft a seller reply to a buyer question from the listing | Listing and policy | `retrieve-draft-escalate` | Seller sends the reply |

## Transportation `transportation`

Buyer: a fleet or network operator. The job is movement of goods or people. Sensitivity: `internal`. Live location of a person is `regulated`.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `fleet` | Propose a recovery when a vehicle is late, with the constraint it honored | Synthetic routes and a delay event | `solver-backed` | No dispatch message sent |
| `passenger` | Answer a trip-status question from the timetable and a booking record | Synthetic booking | `single-tool-agent` | No refund issued |
| `yard-and-terminal` | Sequence trailers at a dock from appointments | Synthetic appointments | `solver-backed` | Planner accepts the sequence |

## Supply chain `supply-chain`

Buyer: a planner. The job is position and exception across nodes, upstream of the truck. Sensitivity: `confidential` for cost and supplier terms.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `planning` | Given one late inbound, propose two feasible recoveries and the customers they affect | Orders, inventory, lanes as CSV | `solver-backed` | The planner accepts one option |
| `procurement` | Compare a quote to the contract clauses that govern price and lead time | Contract PDF and a quote | `extract-cite-verify` | No award decision |
| `logistics-control` | Narrate why a promised date moved, from the event history | Synthetic event log | `single-tool-agent` | No customer notification |

## Manufacturing `manufacturing`

Buyer: a plant reliability or quality lead. Sensitivity: `internal`. Process recipes can be `confidential`.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `quality` | Cluster a shift’s defects and cite the work orders involved | Synthetic defect log | `solver-backed` | No line stoppage by the agent |
| `maintenance` | Draft a work order from a sensor excursion and the last maintenance note | Synthetic historian excerpt | `retrieve-draft-escalate` | Technician accepts the work order |
| `process` | Explain a batch record deviation in the plant’s own vocabulary | Synthetic batch record | `extract-cite-verify` | No setpoint changes |

## Energy `energy`

Buyer: a grid analyst, a plant dispatcher, or a facilities energy manager. Sensitivity: `internal`. Control-system writes are out of the studio’s first dossiers.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `markets-and-forecast` | Explain tomorrow’s load shape from weather and history | Public weather and a synthetic load series | `solver-backed` | No bid submitted |
| `asset-operations` | Summarize an alarm flood into the few events an operator should read | Synthetic alarms | `retrieve-draft-escalate` | No control command |
| `facilities` | Recommend a demand-response window from a building’s interval data | Synthetic interval meter | `single-tool-agent` | No setpoint written to a BMS |

## Agriculture `agriculture`

Buyer: a grower, an agronomist, or a cooperative advisor. Sensitivity: `internal`. Precise field boundaries tied to a person can be sensitive; use a fictional farm.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `crop-advisory` | Explain a scouting note against the crop stage and the label constraints the advisor already listed | Synthetic scouting note and a label excerpt | `extract-cite-verify` | No application rate prescribed beyond the supplied label excerpt |
| `farm-operations` | Turn a week’s jobs into a weather-aware sequence | Task list and a public forecast | `single-tool-agent` | Grower accepts the sequence |
| `supply` | Draft a lot’s story from harvest, storage, and shipment events | Synthetic lot events | `single-tool-agent` | No certificate issued |

## Real estate `real-estate`

Buyer: a broker, an asset manager, or a property manager. Sensitivity: `internal`. Fair-housing rules apply to anything a renter or buyer sees.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `brokerage` | Compare listings to a written buyer brief and cite the listing fields | Synthetic listings | `extract-cite-verify` | No steering language, no demographic inference |
| `asset-management` | Explain a rent roll’s variance versus the underwriting | Synthetic rent roll | `solver-backed` | No investor letter sent |
| `property-management` | Draft a maintenance triage from a resident message | Synthetic ticket and a playbook | `retrieve-draft-escalate` | Emergency language always escalates to a person |

## Hospitality `hospitality`

Buyer: a hotel commercial lead or a travel operator. Sensitivity: `internal`. Card data never enters the prompt.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `stay` | Plan a stay from preferences, availability, and house rules | Synthetic availability and a preference card | `role-crew` | No booking without confirmation |
| `revenue` | Explain why a night’s rate moved | Synthetic pace report | `single-tool-agent` | No rate filed |
| `guest-messaging` | Draft a reply to a pre-arrival question from the property guide | Property guide | `retrieve-draft-escalate` | Agent does not promise compensation |

A live booking with a second agent and a payment is a `counterparty` dossier. Study the Fetch.ai travel and payment examples only after the draft-and-confirm dossier exists.

## Legal `legal`

Buyer: a counsel operations lead or a law-firm knowledge lead. Sensitivity: `regulated` for client matter content. The product is a cited extract. The lawyer decides.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `contracting` | Highlight change of control, liability cap, renewal, and assignment, each with a span | Ten synthetic or licensed NDAs | `extract-cite-verify` | No “safe to sign” |
| `matter-work` | Build a chronology from a small production set | Synthetic emails | `extract-cite-verify` | No privilege call by the agent |
| `knowledge` | Answer “what did we advise last time?” from an approved memo bank | Firm-approved memos, synthetic in the demo | `retrieve-draft-escalate` | Memo author is named; agent does not invent a prior position |

## Human resources `human-resources`

Buyer: a recruiting ops lead or an HRBP. Sensitivity: `regulated` for candidate and employee records. Hiring decisions stay with people.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `talent` | Structured screen: which required skills appear in the résumé, with the line cited | A job description and synthetic résumés | `extract-cite-verify` | No rank presented as a hiring decision, no protected-class inference |
| `employee-experience` | Answer policy questions from the handbook | Handbook | `retrieve-draft-escalate` | No exception granted |
| `people-ops` | Draft a job description from a manager’s bullet notes and a level guide | Level guide | `single-tool-agent` | Manager publishes it |

## Entertainment `entertainment`

Buyer: a programming or audience lead. Sensitivity: `public` for published catalogs, `confidential` for unreleased titles and windows.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `programming` | Recommend a title from a stated taste and explain the match from catalog fields | Public or synthetic catalog | `single-tool-agent` | No fabricated cast, year, or availability |
| `editorial` | Summarize overnight coverage with links | Public articles | `role-crew` | No unpublished allegation treated as fact |
| `rights` | List which window a contract excerpt grants | Contract excerpt | `extract-cite-verify` | No clearance decision |

## Gaming `gaming`

Buyer: a live-ops designer or a support lead for a game. Sensitivity: `internal`. Player assistance uses the game’s public rules.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `live-ops` | Explain a player’s failed action from the public rules and the event log | Synthetic event log and the rules wiki | `extract-cite-verify` | No economy grants, no exploit instructions |
| `design` | Turn a design note into acceptance checks | Design note | `single-tool-agent` | Designer accepts the checks |
| `community` | Draft a response to a known-issue thread from the status page | Status page | `retrieve-draft-escalate` | Community manager posts it |

## Cybersecurity `cybersecurity`

Buyer: a detection lead or an incident commander. Sensitivity: `confidential`. Dossiers describe telemetry, a detection hypothesis at the level of an outcome, and the analyst handoff. They do not include exploit steps, payloads, or offensive procedures. Offensive automation is outside this catalog.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `detection` | Group related alerts and draft an analyst note with the evidence ids | Synthetic alerts | `retrieve-draft-escalate` | No containment action |
| `exposure` | Compare an asset inventory to a stated patch policy and list gaps | Synthetic inventory and a policy | `solver-backed` | No scanning instructions beyond reading the inventory |
| `security-engineering` | Review an agent design for data leaving the boundary | The dossier under review | `role-crew` | Reviewer files the findings |

## Software `software`

Buyer: an engineering manager. Sensitivity: `internal` for private repos, `public` for open source. These sectors are the teaching cases for the patterns other industries reuse.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `code-review` | Review a diff against a written checklist and cite the lines | A fixture diff | `role-crew` | No merge |
| `issue-triage` | Label an issue and name the missing information | Fixture issues | `retrieve-draft-escalate` | No close and no assignment without a person |
| `developer-experience` | Answer a question from the repo’s docs and the failing test output | Docs and a test log | `single-tool-agent` | No production deploy |

## Research `research`

Buyer: an analyst, a scientist, or a chief of staff. Sensitivity follows the corpus. The failure mode is a fluent memo with a broken citation.

| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `desk-research` | Produce a memo that answers a question only from a supplied corpus | A folder of sources | `role-crew` | Every claim has a span, or it is marked unknown |
| `competitive` | Extract comparable facts into a table with sources | Public pages saved to disk | `extract-cite-verify` | No scraping behind a login in the week-one slice |
| `knowledge-base` | Multi-step question answering with an explicit stop when retrieval is weak | A small wiki | `retrieve-draft-escalate` | Weak retrieval escalates to “unknown” |

---

## Adding a sector

A new sector needs a buyer, a system of record, a sensitivity class, a first job, and a week-one boundary that a second engineer agrees is buildable on synthetic data. Add it to this file in the same table shape before writing the dossier. A new industry needs the same, plus a sentence on who is liable when the agent is wrong.
