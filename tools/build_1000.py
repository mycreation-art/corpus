"""1000-zip looped build: per zip = 13 seed cases + 12 topic-themed generated cases.

Each zip is a complete, independently validated corpus (full section-10 validator +
G1-G9 packaging gates). Topics are unique (sector x fictional place) per zip, and
SEEN_TARGETS is global across all zips so no two zips share a generated target.
Resume-safe: completed zips (file + INDEX entry + sha match) are skipped.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
SNAP = os.path.join(ROOT, "seed_snapshot")
ZIPS = os.path.join(ROOT, "zips")
INDEX_PATH = os.path.join(ROOT, "INDEX.json")
N_ZIPS = int(sys.argv[1]) if len(sys.argv) > 1 else 1000

sys.path.insert(0, TOOLS)
import gen  # noqa: E402
from common import STAGING, jsonl_read, jsonl_write  # noqa: E402

PER_ZIP_SPEC = [("recon", 2), ("covenant", 1), ("extract", 2), ("demand", 1),
                ("school", 3), ("secretariat", 1), ("research", 1), ("puzzles", 1)]  # = 12


def run(cmd, env_extra=None, tag=""):
    env = {**os.environ, **(env_extra or {})}
    r = subprocess.run(cmd, cwd=TOOLS, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAILED %s: %s" % (tag, cmd), flush=True)
        print(r.stdout[-3000:], flush=True)
        print(r.stderr[-3000:], flush=True)
        raise SystemExit("BUILD ABORTED at %s" % tag)
    return r.stdout


def main():
    os.makedirs(ZIPS, exist_ok=True)
    index = {"schema": "craftly.corpus-1000-zips.index.v1",
             "generator": "build_1000.py (per-zip full section-10 validation + G1-G9 packaging gates)",
             "entries": []}
    if os.path.exists(INDEX_PATH):
        index = json.load(open(INDEX_PATH, encoding="utf-8"))
    done = {e["file"] for e in index["entries"]
            if os.path.exists(os.path.join(ROOT, e["file"]))
            and hashlib.sha256(open(os.path.join(ROOT, e["file"]), "rb").read()).hexdigest() == e["sha256"]}

    seed_cases = jsonl_read(os.path.join(SNAP, "CASES.jsonl"))
    seed_roles = jsonl_read(os.path.join(SNAP, "ROLE-CANDIDATES.jsonl"))
    print("seed: %d cases / %d roles" % (len(seed_cases), len(seed_roles)), flush=True)

    for z in range(1, N_ZIPS + 1):
        fname = "zips/corpus-%04d.zip" % z
        if fname in done:
            continue
        gen.set_topic(z)
        # restore pristine seed staging
        if os.path.exists(STAGING):
            shutil.rmtree(STAGING)
        shutil.copytree(SNAP, STAGING)
        gen.GEN_CASES[:] = []
        gen.GEN_ROLES[:] = []
        gen.generate(PER_ZIP_SPEC)
        cases = seed_cases + list(gen.GEN_CASES)
        roles = seed_roles + list(gen.GEN_ROLES)
        jsonl_write(os.path.join(STAGING, "CASES.jsonl"), cases)
        jsonl_write(os.path.join(STAGING, "ROLE-CANDIDATES.jsonl"), roles)

        out = run([sys.executable, "validate.py"],
                  {"EXPECT_CASES": str(len(cases)), "EXPECT_ROLES": str(len(roles))},
                  tag="validate zip %04d" % z)
        checks = next(l for l in out.splitlines() if "passed" in l and "failed" in l)
        if ", 0 failed" not in checks:
            raise SystemExit("VALIDATION GATE FAILED for zip %04d: %s" % (z, checks))

        run([sys.executable, "package.py"], {"ZIP_OUT": os.path.join(ROOT, fname)},
            tag="package zip %04d" % z)

        blob = open(os.path.join(ROOT, fname), "rb").read()
        t = gen.TOPIC
        index["entries"].append({
            "file": fname,
            "zip_index": z,
            "topic": {"sector_en": t["sector_en"], "sector_bn": t["sector_bn"],
                      "place_en": t["place_en"], "place_bn": t["place_bn"]},
            "batch_id": "craftly-r9-v16-z%04d" % z,
            "cases": len(cases), "roles": len(roles),
            "validation": checks.strip(),
            "gates": "G1-G9 pass",
            "bytes": len(blob),
            "sha256": hashlib.sha256(blob).hexdigest(),
        })
        with open(INDEX_PATH, "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=1)
        print("[%04d/%d] %s | %s %s | %s" % (
            z, N_ZIPS, fname, t["place_en"], t["sector_en"], checks.strip()), flush=True)

    print("DONE: %d zips indexed" % len(index["entries"]), flush=True)


if __name__ == "__main__":
    main()
