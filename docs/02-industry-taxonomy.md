# 02 — Unified Industry, Sector & Business Function Taxonomy

> **Status:** v1.0 (Unified Taxonomy — preserves all 61 sectors from `TAXONOMY.md` and expands to the 30 configurable industry groups + 18 cross-industry business functions from `usecase-prd0.md`)
> **Single Source of Truth:** Machine-readable YAML files in `knowledge/taxonomy/` are generated/synced from this taxonomy. Do not hardcode industries in frontend components. Supports future mapping to ISIC, NAICS, and NIC codes.

---

## 1. Taxonomy Rules & Sensitivity Classes

- **Industry**: Who buys and which regulatory/liability climate governs the system.
- **Sector**: A specific system of record plus the person who owns the decision. A dossier spanning two systems of record (e.g., clinical care and payer ops) is two dossiers.
- **Business Function**: Cross-industry operational capability (HR, Finance, Support, Legal, IT Ops, etc.) allowing multidirectional discovery independent of vertical industry.
- **First Job**: The safest, most replayable week-one on-ramp for a sector. Write it before adjacent high-risk jobs.

| Sensitivity | Demo & Governance Requirement |
|---|---|
| `public` | Public corpus. Still cite sources. |
| `internal` | Business data. Use synthetic or scrubbed extract. |
| `confidential` | Strategy, pricing, unpublished financials, security telemetry. Synthetic only. |
| `regulated` | PHI, PCI, MNPI, student records (FERPA), attorney-client, HR records. **Synthetic only + mandatory human gate on every outward action.** |

---

## 2. Master Industry Catalogue (30 Configurable Industry Groups)

### 2.1 Core Sector-Mapped Industries (Preserving All 61 Canonical Slugs)

#### 01. Healthcare (`healthcare`)
Buyer: Provider ops or clinical informatics lead · Sensitivity: `regulated` · Liability: Clinician owns diagnoses, orders, and patient instructions.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `clinical-operations` | Turn discharge packet into follow-up brief (meds, appointments, open questions) | Discharge PDF + synthetic FHIR-like JSON | `extract-cite-verify` | No diagnosis, no orders, no EHR write |
| `payer-operations` | Assemble prior-auth packet from policy-required chart excerpts | Policy manual + synthetic chart excerpts | `retrieve-draft-escalate` | No auto-submit to payer |
| `life-sciences` | Track which protocol sections a feasibility questionnaire answers | Protocol PDF | `extract-cite-verify` | No subject-level patient data |

#### 02. Banking & Financial Services (`finance` / `banking` / `financial-services`)
Buyer: Research lead, controller, or risk officer · Sensitivity: `confidential` (`regulated` for MNPI/PCI) · Autonomous trading requires broker sandbox, limits, kill switch, and human release.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `markets-research` | Write sourced issuer memo from filings and delayed quote | Public filings + delayed quote | `role-crew` | No orders, no price targets as advice |
| `banking-operations` | Match break between two ledger extracts and draft explanation | Two synthetic CSVs | `solver-backed` | No posting to general ledger |
| `wealth` | Explain household allocation drift against an IPS | Synthetic positions + IPS | `retrieve-draft-escalate` | No trades, no client email |

#### 03. Insurance (`insurance`)
Buyer: Claims or underwriting lead · Sensitivity: `regulated` / `confidential`.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `insurance` | Pull clauses a claim examiner needs for a coverage question | Policy PDF + synthetic claim | `extract-cite-verify` | No coverage determination sent to claimant |

#### 04. Education (`education`)
Buyer: Faculty or student-success lead · Sensitivity: `regulated` (FERPA) for student records, `public` for published catalogs.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `teaching` | Tutor against known lesson with source passage attached | Instructor course notes | `extract-cite-verify` | No grades, no student-record claims |
| `student-success` | Draft outreach note from advisor case notes | Synthetic case notes | `retrieve-draft-escalate` | Advisor sends note |
| `administration` | Answer staff questions from catalog and academic calendar | Public catalog | `single-tool-agent` | No policy exceptions granted |

#### 05. Customer Service (`customer-service` — also Cross-Industry Function)
Buyer: Support ops manager · Sensitivity: `internal` (`regulated` if PCI/PHI appears) · Best first production-shaped agent.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `contact-center` | Draft reply or escalate with policy span attached | Policy markdown + synthetic tickets | `retrieve-draft-escalate` | Billing disputes, safety, legal threats always escalate |
| `success` | Summarize account open issues before renewal call | Synthetic CRM export | `single-tool-agent` | No renewal terms offered |
| `trust-and-safety` | Classify report and route to right queue | Synthetic reports + policy | `retrieve-draft-escalate` | No automated user punishment |

#### 06. Retail (`retail`)
Buyer: Merchandising or store-ops lead · Sensitivity: `internal` (`confidential` for demand/labor plans).
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `merchandising` | Explain a SKU's week (sales, stock, promo) | Synthetic POS + inventory | `solver-backed` | No purchase orders placed |
| `store-operations` | Turn store walk notes into assigned tasks | Synthetic walk notes | `single-tool-agent` | No labor-schedule changes |
| `customer-experience` | Recommend substitute when shelf item is out | Catalog + store stock | `single-tool-agent` | No price changes |

#### 07. E-Commerce (`e-commerce`)
Buyer: Digital merchandiser or conversion lead · Sensitivity: `internal` (payment data `regulated` and forbidden in prompts).
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `catalog` | Answer "which SKU fits this constraint?" citing attribute | Product feed | `extract-cite-verify` | No invented attributes |
| `conversion` | Explain dropped checkout step from session facts | Synthetic session log | `single-tool-agent` | No discounts issued |
| `marketplace` | Draft seller reply to buyer question from listing | Listing + policy | `retrieve-draft-escalate` | Seller sends reply |

#### 08. Transportation (`transportation`)
Buyer: Fleet or network operator · Sensitivity: `internal` (live person location `regulated`).
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `fleet` | Propose recovery when vehicle is late, citing honored constraint | Synthetic routes + delay event | `solver-backed` | No dispatch message sent |
| `passenger` | Answer trip-status question from timetable and booking | Synthetic booking | `single-tool-agent` | No refund issued |
| `yard-and-terminal` | Sequence trailers at dock from appointments | Synthetic appointments | `solver-backed` | Planner accepts sequence |

#### 09. Supply Chain & Logistics (`supply-chain` / `logistics`)
Buyer: Supply planner · Sensitivity: `confidential` for cost and supplier terms.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `planning` | Given one late inbound, propose two feasible recoveries and affected customers | Orders, inventory, lanes CSV | `solver-backed` | Planner accepts one option |
| `procurement` | Compare quote to contract clauses governing price and lead time | Contract PDF + quote | `extract-cite-verify` | No award decision |
| `logistics-control` | Narrate why promised date moved from event history | Synthetic event log | `single-tool-agent` | No customer notification |

#### 10. Manufacturing (`manufacturing`)
Buyer: Plant reliability or quality lead · Sensitivity: `internal` (`confidential` for process recipes).
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `quality` | Cluster shift defects and cite work orders involved | Synthetic defect log | `solver-backed` | No line stoppage by agent |
| `maintenance` | Draft work order from sensor excursion and last maintenance note | Synthetic historian excerpt | `retrieve-draft-escalate` | Technician accepts work order |
| `process` | Explain batch record deviation in plant vocabulary | Synthetic batch record | `extract-cite-verify` | No setpoint changes |

#### 11. Energy (`energy`)
Buyer: Grid analyst, dispatcher, or facilities energy manager · Sensitivity: `internal` · Control-system writes excluded from first dossiers.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `markets-and-forecast` | Explain tomorrow's load shape from weather and history | Public weather + synthetic load | `solver-backed` | No bid submitted |
| `asset-operations` | Summarize alarm flood into key operator events | Synthetic alarms | `retrieve-draft-escalate` | No control command |
| `facilities` | Recommend demand-response window from interval meter data | Synthetic interval meter | `single-tool-agent` | No setpoint written to BMS |

#### 12. Agriculture (`agriculture`)
Buyer: Grower, agronomist, or co-op advisor · Sensitivity: `internal` (use fictional farm).
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `crop-advisory` | Explain scouting note against crop stage and supplied label constraints | Synthetic scouting note + label | `extract-cite-verify` | No rate prescribed beyond supplied label |
| `farm-operations` | Turn week's jobs into weather-aware sequence | Task list + public forecast | `single-tool-agent` | Grower accepts sequence |
| `supply` | Draft lot story from harvest, storage, and shipment events | Synthetic lot events | `single-tool-agent` | No certificate issued |

#### 13. Real Estate (`real-estate`)
Buyer: Broker, asset manager, or property manager · Sensitivity: `internal` · Fair-housing rules apply.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `brokerage` | Compare listings to written buyer brief citing listing fields | Synthetic listings | `extract-cite-verify` | No steering language or demographic inference |
| `asset-management` | Explain rent roll variance vs underwriting | Synthetic rent roll | `solver-backed` | No investor letter sent |
| `property-management` | Draft maintenance triage from resident message | Synthetic ticket + playbook | `retrieve-draft-escalate` | Emergency language always escalates |

#### 14. Hospitality & Travel (`hospitality` / `travel-and-tourism`)
Buyer: Hotel commercial lead or travel operator · Sensitivity: `internal` (card data forbidden) · Live booking with payment is a later `counterparty` dossier.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `stay` | Plan stay from preferences, availability, and house rules | Synthetic availability + preferences | `role-crew` | No booking without confirmation |
| `revenue` | Explain why a night's rate moved | Synthetic pace report | `single-tool-agent` | No rate filed |
| `guest-messaging` | Draft reply to pre-arrival question from property guide | Property guide | `retrieve-draft-escalate` | No compensation promised |

#### 15. Legal (`legal`)
Buyer: Counsel ops or law-firm knowledge lead · Sensitivity: `regulated` · Product is a cited extract; lawyer decides.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `contracting` | Highlight change of control, liability cap, renewal, assignment with spans | 10 synthetic/licensed NDAs | `extract-cite-verify` | No "safe to sign" |
| `matter-work` | Build chronology from small production set | Synthetic emails | `extract-cite-verify` | No privilege call |
| `knowledge` | Answer "what did we advise last time?" from approved memo bank | Synthetic firm-approved memos | `retrieve-draft-escalate` | Memo author named; never invent prior position |

#### 16. Human Resources (`human-resources` — also Cross-Industry Function)
Buyer: Recruiting ops lead or HRBP · Sensitivity: `regulated` · Hiring decisions stay with people.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `talent` | Structured screen: which required skills appear in résumé with cited line | JD + synthetic résumés | `extract-cite-verify` | No hiring rank, no protected-class inference |
| `employee-experience` | Answer policy questions from handbook | Handbook | `retrieve-draft-escalate` | No exception granted |
| `people-ops` | Draft JD from manager bullets and level guide | Level guide | `single-tool-agent` | Manager publishes it |

#### 17. Media, Entertainment & Gaming (`entertainment` / `gaming`)
Buyer: Programming, editorial, or live-ops lead · Sensitivity: `public` (published) / `confidential` (unreleased) / `internal`.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `programming` | Recommend title from stated taste citing catalog fields | Public/synthetic catalog | `single-tool-agent` | No fabricated cast, year, availability |
| `editorial` | Summarize overnight coverage with links | Public articles | `role-crew` | No unpublished allegation as fact |
| `rights` | List which window a contract excerpt grants | Contract excerpt | `extract-cite-verify` | No clearance decision |
| `live-ops` | Explain player failed action from public rules and event log | Synthetic event log + rules wiki | `extract-cite-verify` | No economy grants, no exploit instructions |
| `design` | Turn design note into acceptance checks | Design note | `single-tool-agent` | Designer accepts checks |
| `community` | Draft response to known-issue thread from status page | Status page | `retrieve-draft-escalate` | Community manager posts it |

#### 18. Cybersecurity (`cybersecurity`)
Buyer: Detection lead or incident commander · Sensitivity: `confidential` · Defensive-only; offensive payloads/exploits excluded.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `detection` | Group related alerts and draft analyst note with evidence IDs | Synthetic alerts | `retrieve-draft-escalate` | No containment action |
| `exposure` | Compare asset inventory to patch policy and list gaps | Synthetic inventory + policy | `solver-backed` | No scanning beyond reading inventory |
| `security-engineering` | Review an agent design for data leaving boundary | Dossier under review | `role-crew` | Reviewer files findings |

#### 19. Software & Information Technology (`software` / `information-technology`)
Buyer: Engineering manager · Sensitivity: `internal` / `public` · Teaching cases for patterns reused elsewhere.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `code-review` | Review diff against written checklist citing lines | Fixture diff | `role-crew` | No merge |
| `issue-triage` | Label issue and name missing information | Fixture issues | `retrieve-draft-escalate` | No close/assign without human |
| `developer-experience` | Answer question from repo docs and failing test output | Docs + test log | `single-tool-agent` | No production deploy |

#### 20. Research (`research` — also Cross-Industry Function)
Buyer: Analyst, scientist, or chief of staff · Sensitivity follows corpus.
| Sector slug | First job | System of record | Pattern | Week-one boundary |
|---|---|---|---|---|
| `desk-research` | Produce memo answering question only from supplied corpus | Folder of sources | `role-crew` | Every claim has span or marked unknown |
| `competitive` | Extract comparable facts into table with sources | Public pages saved to disk | `extract-cite-verify` | No scraping behind login |
| `knowledge-base` | Multi-step QA with explicit stop on weak retrieval | Small wiki | `retrieve-draft-escalate` | Weak retrieval escalates to "unknown" |

---

### 2.2 Expanded Atlas Industry Groups (21–30 — Configured in `knowledge/taxonomy/industries.yaml`)

| # | Industry Slug | Initial Sectors / Domains | Representative First Jobs | Default Sensitivity |
|---|---|---|---|---|
| 21 | `government` | Central, state, local administration | Scheme QA, grievance classification, compliance evidence review | `regulated` / `public` |
| 22 | `construction` | Buildings, EPC, civil engineering | Safety checklist triage, drawing/cost variance review | `internal` |
| 23 | `infrastructure` | Highways, bridges, railways | Project delay classification, expenditure variance analysis | `internal` / `confidential` |
| 24 | `aviation` | Airlines, airports, cargo | Maintenance log triage, disruption recovery options | `internal` / `confidential` |
| 25 | `oil-and-gas` | Exploration, refining, distribution | Equipment alarm summarization, HSE incident briefing | `confidential` |
| 26 | `telecommunications` | Mobile, broadband, networks | Network incident triage, churn factor analysis | `internal` / `regulated` |
| 27 | `pharmaceuticals` | Drug discovery, clinical trials, pharmacovigilance | Literature synthesis, adverse event extraction (synthetic) | `regulated` |
| 28 | `sports-and-fitness` | Academies, athletes, associations | Training log summarization, performance trend analysis | `internal` |
| 29 | `environmental-services` | Waste, pollution, conservation | Sensor anomaly reporting, waste stream classification | `public` / `internal` |
| 30 | `mining` & `defence-public-safety` | Extraction, emergency services, disaster response | Equipment failure triage, disaster resource coordination brief | `confidential` / `regulated` |

---

## 3. Cross-Industry Business Functions (18 Orthogonal Tags)

Maintained separately from industries in `knowledge/taxonomy/business-functions.yaml` for cross-vertical discovery:

`human-resources` · `finance-and-accounting` · `sales` · `marketing` · `customer-service` · `procurement` · `operations` · `legal` · `risk-management` · `compliance` · `internal-audit` · `it-operations` · `cybersecurity` · `research-and-development` · `project-management` · `supply-chain` · `knowledge-management` · `quality-assurance`.

---

## 4. Adding a New Sector or Industry

A new sector requires: `slug`, `buyer`, `system_of_record`, `sensitivity`, `first_job`, `pattern`, and a `week_one_boundary` buildable on synthetic data. A new industry additionally requires a one-sentence **liability statement** naming who is responsible when the system is wrong.
