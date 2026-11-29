#!/usr/bin/env python3
"""Sync wiki/ (and optionally raw/ text) into Hindsight. Files are only read, never modified.

Each file becomes one Hindsight *document*, keyed by a stable document_id, so re-syncing
replaces that file's memories instead of duplicating them:
    wiki/concepts/foo.md -> document_id "wiki:concepts/foo.md"
    raw/notes/x.md       -> document_id "raw:notes/x.md"   (with --raw)

Change detection (pick one):
    default        content hash vs local .hindsight-sync.json (gitignored)
    --since REV    git diff REV..HEAD (use in CI: --since ${{ github.event.before }})
    --all          resync everything
Deleted files are removed from Hindsight (documents deleted). --dry-run prints the plan only.
"""
import argparse, hashlib, json, subprocess, sys
from _hs import ROOT, bank_id, client, frontmatter

SKIP = {"wiki/index.md", "wiki/log.md"}  # navigation/bookkeeping, not knowledge
TEXT = {".md", ".txt", ".rst"}
MANIFEST = ROOT / ".hindsight-sync.json"
CTX = {"sources": "source summary", "entities": "entity page", "concepts": "concept page",
       "analyses": "analysis", "decisions": "decision record (ADR)", "overview": "team overview"}


def candidates(include_raw):
    out = {}
    for p in sorted((ROOT / "wiki").rglob("*.md")):
        rel = p.relative_to(ROOT).as_posix()
        if rel not in SKIP:
            out[rel] = p
    if include_raw:
        for p in sorted((ROOT / "raw").rglob("*")):
            if p.is_file() and p.suffix in TEXT:
                out[p.relative_to(ROOT).as_posix()] = p
    return out


def doc_id(rel):
    layer, rest = rel.split("/", 1)
    return f"{layer}:{rest}"


def build(rel, path):
    text = path.read_text(encoding="utf-8")
    fm, body = frontmatter(text)
    sub = rel.split("/")[1] if rel.startswith("wiki/") and rel.count("/") > 1 else rel.split("/")[-1][:-3]
    layer = rel.split("/")[0]
    title = fm.get("title") or path.stem.replace("-", " ")
    tags = [f"layer:{layer}", f"kind:{sub}"] + [f"topic:{t}" for t in fm.get("tags", [])]
    return dict(
        content=(body.strip() if body.lstrip().startswith("# ") else f"# {title}\n\n{body.strip()}") if layer == "wiki" else text,
        context=f"Team knowledge base, {CTX.get(sub, 'raw source document')}: {title}",
        document_id=doc_id(rel), tags=tags,
        metadata={"path": rel, "title": title, "updated": str(fm.get("updated", ""))},
    )


def git_changes(rev):
    out = subprocess.run(["git", "diff", "--name-status", rev, "HEAD"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    changed, deleted = set(), set()
    for line in out.splitlines():
        st, *paths = line.split("\t")
        if st.startswith("D"):
            deleted.add(paths[0])
        elif st.startswith("R"):
            deleted.add(paths[0]); changed.add(paths[1])
        else:
            changed.add(paths[0])
    return changed, deleted


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", action="store_true", help="also sync text files under raw/")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--since", metavar="REV")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--wait", action="store_true", help="block until each retain is processed (default: async)")
    a = ap.parse_args()

    files = candidates(a.raw)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() and not a.all else {}
    hashes = {r: hashlib.sha256(p.read_bytes()).hexdigest() for r, p in files.items()}

    if a.since:
        changed, deleted = git_changes(a.since)
        todo = [r for r in files if r in changed or a.all]
        gone = [r for r in deleted if r.startswith(("wiki/", "raw/")) and r not in SKIP and r not in files]
    else:
        todo = [r for r in files if manifest.get(r) != hashes[r]]
        gone = [r for r in manifest if r not in files]

    print(f"bank={bank_id()} upsert={len(todo)} delete={len(gone)} unchanged={len(files) - len(todo)}")
    for r in todo: print("  +", r)
    for r in gone: print("  -", r)
    if a.dry_run or not (todo or gone):
        return

    c = client(); bid = bank_id(); new = dict(manifest)
    for r in todo:
        item = build(r, files[r])
        c.retain(bid, item.pop("content"), retain_async=not a.wait, **item)
        new[r] = hashes[r]
    for r in gone:
        c.documents.delete_document(bid, doc_id(r))
        new.pop(r, None)
    MANIFEST.write_text(json.dumps(new, indent=1, sort_keys=True))
    print("done" + ("" if a.wait else " (retains are async; watch the control plane / operations)"))


if __name__ == "__main__":
    main()
