# Architecture

```
 raw/ (immutable)  --LLM ingest-->  wiki/ (git, PR-reviewed)  --tools/hindsight_sync.py-->  Hindsight bank
   humans add                          source of truth                                     retain: facts, entities,
                                                                                            observations, mental models
 Claude Code / teammates  <--MCP (recall, reflect) / tools/hindsight_ask.py-----------------+
```

**Why both?** The wiki gives reviewable, human-readable, versioned knowledge (the Karpathy pattern).
Hindsight adds fuzzy retrieval across the whole base (semantic + keyword + graph + temporal),
entity resolution, consolidated observations, auto-refreshed mental models and an answer-synthesis
(`reflect`) endpoint that follows our directives — useful as the wiki outgrows `index.md`.

## Mapping
| Wiki | Hindsight |
|---|---|
| one `.md` file | one *document* (`document_id` = `wiki:<path>` / `raw:<path>`); re-sync replaces it |
| frontmatter `tags` | tags `topic:<tag>`; also `layer:*`, `kind:*` (decisions, concepts, ...) |
| frontmatter title/updated, path | `metadata` (returned on recall, used for citations) |
| `overview.md` / conventions | mental models (`bank/config.json`) |
| house rules | directives (`bank/config.json`) |

## Access control
Tags are a *filter*, not security. One bank = one trust boundary. For different audiences
use separate banks (`HINDSIGHT_BANK`) and keep the server behind `HINDSIGHT_API_KEY` (already
enforced by `docker-compose.yml`; the MCP endpoint is open otherwise).

## Cost notes
Every retain runs LLM extraction. The sync only sends changed files; consider
`HINDSIGHT_API_RETAIN_BATCH_ENABLED=true` for provider batch pricing and a cheap `LLM_MODEL`.
