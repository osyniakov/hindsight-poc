# Team Knowledge Base (LLM Wiki + Hindsight)

A team knowledge base following Karpathy's **LLM Wiki** pattern
([`docs/llm-wiki-idea.md`](docs/llm-wiki-idea.md)), backed by a
[Hindsight](https://hindsight.vectorize.io) memory bank for retrieval and answers.

- **Git wiki** (`raw/` → `wiki/`): the LLM ingests sources into interlinked, PR-reviewed markdown. Source of truth.
- **Hindsight**: derived index. `tools/hindsight_sync.py` pushes each page as a document (extraction → facts, entities, observations); teammates and Claude Code query it via MCP, `recall`/`reflect`.

See [`docs/architecture.md`](docs/architecture.md) and the schema in [`CLAUDE.md`](CLAUDE.md).

## Setup (once per team)

```bash
cp .env.example .env            # set LLM_API_KEY, HINDSIGHT_API_KEY, POSTGRES_PASSWORD
docker compose up -d            # API :8888, control-plane UI :9999 (host it somewhere shared)
pip install -r requirements.txt
python3 tools/hindsight_bank.py # create bank, missions, directives, mental models (bank/config.json)
python3 tools/hindsight_sync.py --raw --all
```

Each teammate: set `HINDSIGHT_URL`, `HINDSIGHT_API_KEY`, `HINDSIGHT_BANK` in their environment
(or `.env`). Claude Code picks up `.mcp.json` automatically (`recall`/`reflect` tools).
For CI sync add repo secrets `HINDSIGHT_URL`, `HINDSIGHT_API_KEY`
(`.github/workflows/hindsight-sync.yml` lints and syncs on merges to `main`).

## Daily use

1. Drop a source in `raw/` and tell Claude: *"ingest raw/2026-11-postmortem.md"*.
2. Review the resulting wiki PR; on merge CI syncs to Hindsight (or run `python3 tools/hindsight_sync.py`).
3. Ask: `python3 tools/hindsight_ask.py reflect "why did we choose X?" --tags kind:decisions`, or just ask Claude.
4. Periodically: *"lint the wiki"*.

## Tools

| Command | Purpose |
|---|---|
| `tools/lint.py` | broken links, orphans, index gaps, frontmatter |
| `tools/search.py` | offline keyword search over `wiki/` |
| `tools/hindsight_bank.py` | idempotent bank setup from `bank/config.json` |
| `tools/hindsight_sync.py` | sync changed pages (`--dry-run`, `--all`, `--since REV`, `--raw`) |
| `tools/hindsight_ask.py` | `recall` / `reflect` from the terminal |

## Notes and caveats

- Everything synced goes through your configured LLM provider: keep secrets/personal data out of `raw/` and `wiki/`.
- Tags scope retrieval but are not access control; use separate banks and the API key for real boundaries.
- Only text sources (`.md/.txt/.rst`) are synced by the script. For PDFs/DOCX use `hindsight memory retain-files` and summarize them into `raw/` + `wiki/sources/` as usual.
- The Hindsight tooling was verified against the `hindsight-client` 1.3.0 signatures and a mock client; it has not been run against a live server yet. Run the setup steps above and report anything off.
