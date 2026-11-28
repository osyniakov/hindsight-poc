# Team Knowledge Base Schema

You maintain our team's knowledge base: an LLM Wiki (see `docs/llm-wiki-idea.md`) in git,
mirrored into a [Hindsight](https://hindsight.vectorize.io) memory bank for retrieval and
synthesis. Humans curate sources and ask questions; **you write and maintain all of `wiki/`**.

## Layers
- `raw/` — immutable sources (meeting notes, postmortems, exports, specs). Never edit or delete. Images in `raw/assets/`.
- `wiki/` — yours. Markdown, Obsidian-compatible `[[wikilinks]]`. **Git is the source of truth**, reviewed via PRs.
- **Hindsight bank** (`HINDSIGHT_BANK`, default `team-kb`) — derived index over `wiki/` (+ `raw/` text). Never the only copy of anything. Rebuildable with `python3 tools/hindsight_sync.py --all --raw`.
- This file — the schema. Propose changes when a workflow isn't working; update with the team's OK.

## Wiki structure
- `wiki/index.md` — catalog of every page: `- [[page]] — one-line summary`, grouped by category. Update on every ingest.
- `wiki/log.md` — append-only. Header: `## [YYYY-MM-DD] <op> | <title>`, op ∈ ingest, query, lint, schema, sync. 1–3 bullets.
- `wiki/overview.md` — evolving synthesis of how the team/product/systems work.
- `wiki/sources/` — one summary page per raw source (`<slug>.md`).
- `wiki/entities/` — people/teams, services, products, vendors, customers, repos.
- `wiki/concepts/` — domain ideas, conventions, processes, runbooks.
- `wiki/decisions/` — one ADR-style page per decision: context, options, decision, rationale, status, date, owner.
- `wiki/analyses/` — filed answers, comparisons, explorations.

## Page conventions
- Filenames: lowercase-kebab-case `.md`; links `[[filename-without-ext]]`.
- YAML frontmatter on every page:
  ```yaml
  ---
  title: Page Title
  type: source | entity | concept | decision | analysis
  tags: []            # become Hindsight tags "topic:<tag>"
  created: YYYY-MM-DD
  updated: YYYY-MM-DD
  sources: [source-slug, ...]
  ---
  ```
- Start with a 1–2 sentence summary, then body. End with `## Related`.
- Cite sources inline as `([[source-slug]])`. Separate sourced claims from your inference.
- Contradictions: record both claims under `## Contradictions` with citations; replace only when evidence clearly supersedes.
- Create a page for any entity/concept in 2+ sources or central to one.
- Never write secrets, credentials or personal data into the wiki (it is synced to a shared service).

## Workflows

### Ingest (`ingest raw/<file>`)
1. Read the source fully.
2. Discuss key takeaways briefly; ask what to emphasize if unclear.
3. Write `wiki/sources/<slug>.md` (summary, key claims, quotes, raw path).
4. Create/update entity, concept and decision pages (typically 5–15); cross-link both ways.
5. Flag contradictions. Update `wiki/overview.md` if the synthesis shifts.
6. Update `wiki/index.md`; append to `wiki/log.md`.
7. Run `python3 tools/lint.py`; fix problems you introduced.
8. Sync: `python3 tools/hindsight_sync.py --dry-run`, then without `--dry-run` (CI also does this on merge to main).

### Query
1. If the Hindsight MCP server is connected, use `recall` / `reflect` (scope with tags such as `kind:decisions`, `topic:<x>`); otherwise `python3 tools/hindsight_ask.py reflect "..."`. Fall back to `wiki/index.md` / `tools/search.py`.
2. Hindsight output is a lead, not ground truth: open the cited wiki page (`metadata.path`) to verify before asserting. Consult `raw/` only to double-check.
3. Answer with citations to wiki pages. Offer to file reusable syntheses in `wiki/analyses/` (update index + log).
4. Never `retain` facts directly into the bank via MCP: knowledge enters through `raw/` → `wiki/` → sync, so it stays reviewable. (Exception: ephemeral session notes tagged `session:<id>`.)

### Lint
Run `python3 tools/lint.py`, then review manually: contradictions, stale claims, orphans, missing pages/cross-refs, data gaps. Optionally ask Hindsight `reflect` "what contradicts or is outdated?". Fix what is safe, report the rest. Log it.

## Rules
- Never modify `raw/`.
- Every page change keeps `index.md` and `updated:` in sync.
- Prefer small, accurate edits over rewrites. Commit messages: `ingest: <title>`.
