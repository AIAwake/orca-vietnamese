#!/usr/bin/env python3
"""Refresh the Vietnamese pack for a new Orca release, then publish it through the repo's own catalog.

One documented flow (run from the repo root, Python 3.9+, `gh` and `orca` on PATH, `gh` signed in):

  python3 scripts/refresh.py status                 # latest Orca release vs. the one the pack follows
  python3 scripts/refresh.py todo [--orca X.Y.Z]    # write work/todo.json: strings to translate (new or English changed)
  ... translate work/todo.json -> work/done.json: a list of {"key": <key from todo>, "vi": <Vietnamese>} ...
  python3 scripts/refresh.py apply work/done.json   # merge, placeholder check (a mismatching string is dropped, English shows)
  python3 scripts/refresh.py check                  # placeholder + coverage check of locales/vi.json (exit 1 on a placeholder mismatch)
  python3 scripts/refresh.py release --push         # bump patch, commit, tag vX.Y.Z, catalog entry, validate, push

`todo` and `apply` never touch git. `apply` drops (never writes) a string whose placeholders differ from the English; `release` refuses when a placeholder mismatch remains, when the tree has other changes,
or when the catalog does not validate. Orca machines pick the release up on their own (catalog auto-update, ~12 h hold).
English source: stablyai/orca `src/renderer/src/i18n/locales/en.json` at tag vX.Y.Z (through `gh api`).
"""
from __future__ import annotations
import argparse, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VI = ROOT / "locales" / "vi.json"
MANIFEST = ROOT / "orca-plugin.json"
CATALOG = ROOT / "orca-catalog.json"
META = ROOT / "scripts" / "orca-source.json"   # {"orcaVersion": "<Orca release the pack follows>"}
WORK = ROOT / "work"                            # scratch, git-ignored
PH = re.compile(r"\{\{[^}]+\}\}|</?[A-Za-z0-9]+/?>|%[sd]|`[^`]+`")
SEP = "\u001f"
EN_PATH = "src/renderer/src/i18n/locales/en.json"


def sh(*a, check=True, cwd=ROOT) -> str:
    r = subprocess.run(list(a), capture_output=True, text=True, cwd=cwd)
    if check and r.returncode:
        sys.exit(f"FAILED {' '.join(a[:3])}: {r.stderr.strip()[:400]}")
    return r.stdout


def flat(o, p=()):
    for k, v in o.items():
        if isinstance(v, dict):
            yield from flat(v, p + (k,))
        else:
            yield p + (k,), v


def setpath(d: dict, path, v):
    for k in path[:-1]:
        d = d.setdefault(k, {})
    d[path[-1]] = v


def en_at(tag: str) -> dict:
    out = sh("gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/stablyai/orca/contents/{EN_PATH}?ref=v{tag}")
    return json.loads(out)


def meta() -> dict:
    return json.loads(META.read_text(encoding="utf-8"))


def latest_orca() -> str:
    return sh("gh", "api", "repos/stablyai/orca/releases/latest", "--jq", ".tag_name").strip().lstrip("v")


def vkey(v: str):
    return tuple(int(x) for x in re.findall(r"\d+", v.split("+")[0].split("-")[0]))


def problems(en: dict, vi: dict) -> dict:
    vmap = dict(flat(vi))
    res = {"missing": [], "placeholder": [], "extra": []}
    emap = dict(flat(en))
    for p, s in emap.items():
        v = vmap.get(p)
        if v is None:
            res["missing"].append(SEP.join(p))
        elif not isinstance(v, str) or sorted(PH.findall(s)) != sorted(PH.findall(v)):
            res["placeholder"].append(SEP.join(p))
    res["extra"] = [SEP.join(p) for p in vmap if p not in emap]
    return res


def cmd_status(a):
    cur, new = meta()["orcaVersion"], latest_orca()
    print(json.dumps({"pack_follows": cur, "orca_latest": new, "due": vkey(new) > vkey(cur)}))
    return 0


def cmd_todo(a):
    cur = meta()["orcaVersion"]
    new = a.orca or latest_orca()
    en_new, en_old = dict(flat(en_at(new))), dict(flat(en_at(cur)))
    vi = dict(flat(json.loads(VI.read_text(encoding="utf-8"))))
    todo = [{"key": SEP.join(p), "en": s, "old_en": en_old.get(p), "vi_now": vi.get(p)}
            for p, s in en_new.items() if p not in vi or en_old.get(p) != s]
    WORK.mkdir(exist_ok=True)
    (WORK / "todo.json").write_text(json.dumps({"orca": new, "items": todo}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"orca {cur} -> {new}: {len(todo)} strings to translate ({sum(1 for t in todo if t['vi_now'] is None)} new, "
          f"{sum(1 for t in todo if t['vi_now'] is not None)} English changed) -> work/todo.json")
    print("Rules for the translator: keep every {{placeholder}}, <0>/</0> tag and `code` span exactly; brand and developer terms "
          "(Orca, Git, branch, commit, worktree, pull request, agent, token) stay English; reuse the wording already in locales/vi.json.")
    return 0


def cmd_apply(a):
    doc = json.loads(Path(a.file).read_text(encoding="utf-8"))
    items = doc["items"] if isinstance(doc, dict) and "items" in doc else doc
    tr = {i["key"]: i["vi"] for i in items} if isinstance(items, list) else dict(items)
    todo = json.loads((WORK / "todo.json").read_text(encoding="utf-8"))
    new = todo["orca"]
    en = en_at(new)
    vi = json.loads(VI.read_text(encoding="utf-8"))
    for k, v in tr.items():
        setpath(vi, k.split(SEP), v)
    out = vi  # keys absent from en.json are kept (plural forms and app-only keys live there); only a placeholder mismatch is dropped
    bad = problems(en, out)["placeholder"]
    for k in bad:  # a wrong placeholder breaks the screen: fall back to Orca's English until it is retranslated
        p = k.split(SEP)
        d = out
        for x in p[:-1]:
            d = d[x]
        del d[p[-1]]
    if bad:
        print(f"{len(bad)} strings had placeholder mismatches and were dropped (English shows until retranslated):")
        print(json.dumps([b.replace(SEP, '.') for b in bad[:30]], ensure_ascii=False))
    VI.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    META.write_text(json.dumps({"orcaVersion": new}, indent=2) + "\n", encoding="utf-8")
    print(f"applied {len(tr)} strings; pack now follows Orca {new}; {len(list(flat(out)))} strings")
    return 0


def cmd_check(a):
    en = en_at(meta()["orcaVersion"])
    pr = problems(en, json.loads(VI.read_text(encoding="utf-8")))
    print({k: len(v) for k, v in pr.items()}, "(missing = English shows; placeholder = blocks release)")
    if pr["placeholder"]:
        print("placeholder mismatch:", json.dumps([b.replace(SEP, ".") for b in pr["placeholder"][:30]], ensure_ascii=False))
    return 1 if pr["placeholder"] else 0


def bump(v: str) -> str:
    x = v.split(".")
    x[-1] = str(int(x[-1]) + 1)
    return ".".join(x)


def cmd_release(a):
    if cmd_check(a):
        sys.exit("check failed: not releasing")
    dirty = [l for l in sh("git", "status", "--porcelain").splitlines() if not l[3:].startswith("work/")]
    allowed = {"locales/vi.json", "scripts/orca-source.json"}
    if any(l[3:] not in allowed for l in dirty):
        sys.exit("tree has changes other than locales/vi.json and scripts/orca-source.json: commit or revert them first")
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    ver = bump(man["version"])
    man["version"] = ver
    MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sh("git", "add", "locales/vi.json", "scripts/orca-source.json", "orca-plugin.json")
    sh("git", "commit", "-q", "-m", f"release: {ver} (Orca {meta()['orcaVersion']})")
    sh("git", "tag", "-a", f"v{ver}", "-m", f"v{ver}")
    ent = json.loads(sh("orca", "plugin", "release-entry", ".", "--json"))["result"]["entry"]
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    p = cat["plugins"][0]
    p["source"]["ref"] = f"refs/tags/v{ver}"
    p["releases"].insert(0, ent)
    CATALOG.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sh("orca", "plugin", "validate", "orca-catalog.json")
    sh("git", "add", "orca-catalog.json")
    sh("git", "commit", "-q", "-m", f"catalog: add {ver}")
    print(f"released {ver}: commit {ent['commit'][:10]}, hash {ent['contentHash'][:12]}")
    if a.push:
        sh("git", "push", "-q", "origin", "main", f"v{ver}")
        print("pushed main + tag; machines with catalog auto-update move to it about 12 h after they first see it")
    else:
        print("not pushed (add --push)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("status")
    t = sp.add_parser("todo"); t.add_argument("--orca")
    p = sp.add_parser("apply"); p.add_argument("file")
    sp.add_parser("check")
    r = sp.add_parser("release"); r.add_argument("--push", action="store_true")
    a = ap.parse_args()
    return {"status": cmd_status, "todo": cmd_todo, "apply": cmd_apply, "check": cmd_check, "release": cmd_release}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
