# Plain LLM Wiki vs. LLM Wiki + Hindsight

Who benefits from what, for **humans and agents**, across five roles.
Written for deciding whether (and for whom) the Hindsight layer is worth running.

- **A. Plain LLM Wiki**: the blueprint pattern. `raw/` → `wiki/` markdown in git, navigated via `index.md`, links, grep/`tools/search.py`, and the LLM reading pages.
- **B. LLM Wiki + Hindsight (this repo)**: the same git wiki, plus every page synced into a Hindsight bank that adds semantic/keyword/graph/temporal retrieval (`recall`), LLM-synthesized answers under team directives (`reflect`), consolidated observations and auto-refreshed mental models. Git stays the source of truth ([architecture](architecture.md)).

> Basis: Hindsight capabilities are from its public docs (retrieval strategies, consolidation, mental models, directives, tags). We have **not benchmarked** either setup on our own content; the "expected" effects below are reasoned, not measured. Treat the "when A is enough" notes as the default until a real question set says otherwise.

## 1. At a glance

| Dimension | A. Plain wiki | B. Wiki + Hindsight |
|---|---|---|
| Source of truth, review, history | Git + PRs | Same (Hindsight is a rebuildable index) |
| Find by exact name / known page | Excellent (index, links, grep) | Same; no gain |
| Find by *meaning* ("how do we handle flaky payments?") | Weak once the wiki outgrows the index; relies on the LLM scanning pages | Strong: semantic + keyword + graph + temporal fusion, entity resolution |
| Answers spanning many pages | Agent reads many pages: slow, context-hungry, can miss | `reflect` retrieves and synthesizes, scoped by tags, with source paths |
| "What did we believe in March?" | Git archaeology | Temporal retrieval over dated facts (quality depends on dates in pages) |
| Standing summaries (conventions, recent decisions) | Hand/LLM-maintained pages | Mental models refresh automatically after new content |
| Enforced answer rules | Prompt text in `CLAUDE.md` | Directives applied inside `reflect` |
| Offline / no infra / no extra LLM cost | Yes | No: server, Postgres, LLM calls on every sync |
| Failure modes | Stale index, slow navigation | Extra moving part; a plausible but wrong synthesis; **drift if sync lags**; vendor/extraction quality |
| Privacy surface | Repo only | Content also goes to the Hindsight server and its LLM provider |
| Setup/ops cost | ~0 | Docker/Postgres, secrets, CI sync, bank config |

## 2. Humans vs. agents

| | Humans | Agents (Claude Code, bots, CI) |
|---|---|---|
| **A. Plain wiki** | Browse in Obsidian/GitHub, follow links, read `index.md`. Great for orientation and deep reading. Poor at "I don't know what it's called". | Reads `index.md` then opens pages. Works well to a few hundred pages; beyond that burns context and misses cross-page facts. No concept of who is asking or what scope. |
| **B. + Hindsight** | Ask in natural language (terminal `hindsight_ask.py`, MCP-enabled chat, control-plane UI) and get a cited answer; still click through to the page. Risk: trusting the synthesis without opening the source. | `recall` for ranked evidence, `reflect` for synthesis, tag filters for scope (`kind:decisions`, `topic:billing`). Smaller context per question, one call instead of a crawl. Risk: acting on a stale or mis-extracted fact; hence the rule "verify via `metadata.path` before asserting". |
| **Best practice** | Treat Hindsight as search; the wiki page is the answer of record. | Retrieve with Hindsight, verify in the wiki, never write to the bank directly (knowledge enters via `raw/` → `wiki/` → sync). |

Agent-specific notes: Hindsight also lets an agent keep *ephemeral* per-session memory (`session:<id>` tags) without polluting the reviewed wiki, and exposes the same bank to different agents/tools via MCP. A plain wiki has neither.

## 3. By role

For each role: what they mostly need, how A serves it, what B adds, and a verdict.

### Engineers
- **Needs:** where things live, how a service works, why a design exists, runbooks at 3 a.m., prior incidents ("have we seen this error?"), onboarding.
- **A:** Good for runbooks and architecture pages with stable names. Error-message or symptom lookups depend on grep luck.
- **B adds:** symptom-to-incident retrieval, "who owns X / what depends on X" via entity/graph links, agents (coding assistants) pulling relevant conventions and ADRs mid-task without loading the wiki.
- **Human UX:** `hindsight_ask.py recall "timeout on checkout"` or the MCP tool inside the editor agent.
- **Verdict:** **Highest value.** Largest corpus, most fuzzy-lookup queries, most agent usage. Keep runbooks in A-style pages, linked from decisions.

### Engineering Managers
- **Needs:** decisions and their rationale, ownership, team agreements, project status, risks, patterns across incidents/retros, onboarding plans.
- **A:** Strong if `decisions/` and `entities/` are kept tidy; cross-cutting questions ("what recurring themes in our last six postmortems?") mean manual reading.
- **B adds:** observations consolidate recurring themes across sources; the `recent-decisions` and `team-conventions` mental models give a standing digest; temporal queries for "what changed since last quarter".
- **Caution:** people-related content (performance, HR) must **not** be ingested; tags are not access control.
- **Verdict:** **High value** for synthesis across many documents, provided retros/postmortems are ingested consistently.

### Product
- **Needs:** customer feedback themes, requirements history, decisions with trade-offs, competitive notes, "did we already consider X?".
- **A:** Fine for specs and decision pages. Weak for mining many interview/feedback sources for patterns.
- **B adds:** `reflect` over feedback sources with topic tags ("what do customers say about onboarding?"), contradiction-friendly observations (conflicting feedback kept side by side), temporal view of evolving requirements.
- **Caution:** synthesized "themes" can overstate; check counts and quotes in the source pages. Customer PII stays out of the wiki.
- **Verdict:** **High value** when there are many unstructured sources; moderate otherwise.

### UI/UX specialists
- **Needs:** design system rules, research findings, usability issues, rationale for patterns, accessibility standards, links to assets.
- **A:** Good for design-system and guideline pages (stable vocabulary). Research synthesis across studies is manual.
- **B adds:** cross-study retrieval ("what did we learn about the checkout flow?"), linking findings to decisions via entities.
- **Limits:** the pipeline is **text-only**. Figma files, screenshots, prototypes and recordings are not understood by the sync (images/PDFs need separate handling and a written summary in `raw/` → `wiki/sources/`). Visual knowledge is where both setups are weakest.
- **Verdict:** **Moderate.** Benefit comes from research-note retrieval, not from the visual artifacts themselves.

### Founders
- **Needs:** one-page truth about strategy, bets, metrics, and why decisions were made; fast answers without reading; investor/board context; institutional memory when people leave.
- **A:** `overview.md` and decision pages can serve if the LLM keeps them current; founders rarely browse wikis themselves.
- **B adds:** conversational access ("what did we decide about pricing and why?") with cited sources, standing mental models (strategy/decisions digest), and a durable memory that survives staff turnover and agent changes.
- **Caution:** the founder-facing answer is only as good as ingestion discipline; confidential material (financials, legal, fundraising) needs a **separate bank** and server access policy, not tags.
- **Verdict:** **High value as an interface, low as a store.** Their benefit is the natural-language front door; keep the substance in reviewed wiki pages.

## 4. Role summary

| Role | Main benefit of B over A | Value | Watch out for |
|---|---|---|---|
| Engineers | Fuzzy lookup (symptoms, ownership), leaner agent context | High | Stale sync, trusting unverified recall |
| Eng. Managers | Cross-document synthesis, digests, history | High | Sensitive people data |
| Product | Theme mining across feedback/research | High (many sources) | Overstated themes, PII |
| UI/UX | Cross-study retrieval | Moderate | Text-only pipeline; visuals not covered |
| Founders | Natural-language front door, institutional memory | High (interface) | Confidential data needs its own bank |

## 5. When plain A is enough

Stay with A (skip Hindsight) if: the wiki is under ~100–200 pages and agents navigate it fine; nobody needs temporal or cross-page synthesis; you cannot send content to an external LLM provider; or you do not want to run infrastructure. Revisit when index navigation starts failing: agents missing pages, long context bills, people re-asking answered questions.

## 6. How to evaluate it for us (suggested)

1. Collect ~30 real questions per role (engineers: incident lookups; managers: "why did we...?"; product: feedback themes; founders: strategy recall).
2. Answer each with A only, then with B; have the owner score correctness, citation quality, and time.
3. Track extraction misses and stale answers; decide per role whether B stays on.
4. Review cost (LLM tokens per sync) and the privacy review before widening the corpus.
