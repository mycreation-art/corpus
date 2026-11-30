"""Targeted fix: regenerate the covenant case in zips whose exhibit-ebitda.csv
byte-collides with another zip's. Reuses the existing zip (extract -> remove old
covenant case -> regenerate with widened space + global uniqueness -> re-validate
-> re-package -> update INDEX)."""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile
import collections

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
ZIPS = os.path.join(ROOT, "zips")
INDEX_PATH = os.path.join(ROOT, "INDEX.json")
sys.path.insert(0, TOOLS)
import gen  # noqa: E402
from common import STAGING, jsonl_write  # noqa: E402


def run(cmd, env_extra=None, tag=""):
    env = {**os.environ, **(env_extra or {})}
    r = subprocess.run(cmd, cwd=TOOLS, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAILED %s: %s" % (tag, cmd), flush=True)
        print(r.stdout[-3000:], r.stderr[-3000:], flush=True)
        raise SystemExit("PATCH ABORTED at %s" % tag)
    return r.stdout


def main():
    index = json.load(open(INDEX_PATH, encoding="utf-8"))
    entries = {e["zip_index"]: e for e in index["entries"]}

    # --- pass 1: global registries from all 1000 zips
    all_targets = set()
    ebit_by_zip = {}          # zip -> (cid, csv_sha, (ebitda, oneoff))
    csv_sha_zips = collections.defaultdict(list)
    for e in index["entries"]:
        z = e["zip_index"]
        with zipfile.ZipFile(os.path.join(ROOT, e["file"])) as zf:
            cases = [json.loads(l) for l in zf.read("CASES.jsonl").decode().splitlines() if l.strip()]
            roles = [json.loads(l) for l in zf.read("ROLE-CANDIDATES.jsonl").decode().splitlines() if l.strip()]
            for r in roles:
                if r["target"] != "TYPE public_statistics.gap":
                    all_targets.add(r["target"])
            for c in cases:
                if "-gen-covenant-" in c["id"]:
                    for ex in c["exhibits"]:
                        if ex["path"].endswith("exhibit-ebitda.csv"):
                            raw = zf.read(ex["path"]).decode()
                            rows = [l.split(",") for l in raw.strip().splitlines()[1:]]
                            tup = (int(rows[0][2]), int(rows[1][2]))
                            ebit_by_zip[z] = (c["id"], ex["sha256"][:16], tup)
                            csv_sha_zips[ex["sha256"][:16]].append(z)
    affected = {z for zs in csv_sha_zips.values() if len(zs) > 1 for z in zs}
    # also re-patch any zip whose on-disk bytes no longer match its INDEX sha
    # (e.g. an earlier crashed package run left it rewritten)
    broken = []
    for e in index["entries"]:
        p = os.path.join(ROOT, e["file"])
        if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != e["sha256"]:
            broken.append(e["zip_index"])
    if broken:
        print("broken-vs-INDEX zips: %s" % sorted(broken), flush=True)
    affected |= set(broken)
    affected = sorted(affected)
    healthy_tuples = {t for z, (_c, _s, t) in ebit_by_zip.items() if z not in set(affected)}
    if len(sys.argv) > 1:
        affected = affected[:int(sys.argv[1])]
        print("LIMITED to first %d" % len(affected), flush=True)
    print("affected zips: %d | healthy tuples: %d" % (len(affected), len(healthy_tuples)), flush=True)

    # --- pass 2: patch each affected zip
    for n, z in enumerate(affected, 1):
        fpath = os.path.join(ROOT, "zips/corpus-%04d.zip" % z)
        if os.path.exists(STAGING):
            shutil.rmtree(STAGING)
        os.makedirs(STAGING)
        with zipfile.ZipFile(fpath) as zf:
            zf.extractall(STAGING)
        # remove stale root receipts: package.py regenerates both, and a stale
        # MANIFEST.json in the walk would corrupt the files[] self-listing
        for stale in ("MANIFEST.json", "coverage.json"):
            p = os.path.join(STAGING, stale)
            if os.path.exists(p):
                os.remove(p)
        cases = [json.loads(l) for l in open(os.path.join(STAGING, "CASES.jsonl"), encoding="utf-8") if l.strip()]
        roles = [json.loads(l) for l in open(os.path.join(STAGING, "ROLE-CANDIDATES.jsonl"), encoding="utf-8") if l.strip()]
        ccid = ebit_by_zip[z][0]
        keep_cases = [c for c in cases if c["id"] != ccid]
        keep_roles = [r for r in roles if r["case_id"] != ccid]
        assert len(keep_cases) == len(cases) - 1
        shutil.rmtree(os.path.join(STAGING, "cases", ccid))

        gen.set_topic(z)
        gen.GEN_CASES[:] = []
        gen.GEN_ROLES[:] = []
        gen.COUNTERS = {}
        gen.SEEN_TARGETS = set(all_targets)  # all targets from every zip (old + others)
        # include this zip's OLD tuple so attempt-0 (which deterministically
        # reproduces the original case) is rejected and a fresh case is drawn
        gen.SEEN_EBITDA = set(healthy_tuples) | {ebit_by_zip[z][2]}
        gen.make("covenant", int(ccid.rsplit("-", 1)[1]))
        assert len(gen.GEN_CASES) == 1, "covenant regenerate must produce exactly 1 case"
        new_case = gen.GEN_CASES[0]
        assert new_case["id"] == ccid, "case id mismatch: %s" % new_case["id"]
        jsonl_write(os.path.join(STAGING, "CASES.jsonl"), keep_cases + list(gen.GEN_CASES))
        jsonl_write(os.path.join(STAGING, "ROLE-CANDIDATES.jsonl"), keep_roles + list(gen.GEN_ROLES))

        out = run([sys.executable, "validate.py"],
                  {"EXPECT_CASES": str(len(keep_cases) + 1), "EXPECT_ROLES": str(len(keep_roles) + len(gen.GEN_ROLES))},
                  tag="validate zip %04d" % z)
        checks = next(l for l in out.splitlines() if "passed" in l and "failed" in l)
        if ", 0 failed" not in checks:
            raise SystemExit("VALIDATION GATE FAILED for zip %04d: %s" % (z, checks))
        run([sys.executable, "package.py"], {"ZIP_OUT": fpath}, tag="package zip %04d" % z)

        blob = open(fpath, "rb").read()
        ent = entries[z]
        ent["bytes"] = len(blob)
        ent["sha256"] = hashlib.sha256(blob).hexdigest()
        ent["validation"] = checks.strip()
        with open(INDEX_PATH, "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=1)
        # record the new tuple: parse it back from the fresh zip
        with zipfile.ZipFile(fpath) as zf:
            for c in [json.loads(l) for l in zf.read("CASES.jsonl").decode().splitlines() if l.strip()]:
                if c["id"] == ccid:
                    for ex in c["exhibits"]:
                        if ex["path"].endswith("exhibit-ebitda.csv"):
                            rows = [l.split(",") for l in zf.read(ex["path"]).decode().strip().splitlines()[1:]]
                            healthy_tuples.add((int(rows[0][2]), int(rows[1][2])))
        print("[%03d/%d] zip %04d covenant regenerated | %s" % (n, len(affected), z, checks.strip()), flush=True)

    print("PATCH DONE: %d zips fixed" % len(affected), flush=True)


if __name__ == "__main__":
    main()
