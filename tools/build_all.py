"""build_all.py - seed build + batched generated scale-up with per-batch full validation.

Usage:
    python3 build_all.py --smoke    # smoke: gen.SMOKE_SPEC on top of the seed build
    python3 build_all.py [N]        # N batches (default 10) -> 1000 cases total

Each batch appends its share of every family, rewrites both root JSONLs, and runs the
full validate.py gate (EXPECT_CASES / EXPECT_ROLES passed via env, always computed
dynamically from the rows just written). Any non-zero validator exit aborts the build.
"""
import os
import subprocess
import sys

from common import jsonl_read, jsonl_write
import gen

TOOLS = os.path.dirname(os.path.abspath(__file__))


def run(cmd, extra_env=None):
    env = dict(os.environ)
    if extra_env:
        env.update(extra_env)
    r = subprocess.run(cmd, cwd=TOOLS, env=env)
    if r.returncode != 0:
        raise SystemExit("BUILD ABORTED: command failed (%d): %s" % (r.returncode, " ".join(cmd)))


def main():
    smoke = "--smoke" in sys.argv
    batches = 10
    for a in sys.argv[1:]:
        if a.isdigit():
            batches = int(a)

    # 1. deterministic seed build (13 cases / 26 roles) from scratch
    run([sys.executable, "build_f.py"])
    run([sys.executable, "build_g.py"])
    all_cases = jsonl_read("CASES.jsonl")
    all_roles = jsonl_read("ROLE-CANDIDATES.jsonl")
    print("seed build: %d cases / %d roles" % (len(all_cases), len(all_roles)))

    if smoke:
        schedule = [("smoke", gen.SMOKE_SPEC)]
    else:
        schedule = []
        for b in range(1, batches + 1):
            spec = [(fam, t // batches + (1 if b <= t % batches else 0)) for fam, t in gen.PLAN]
            schedule.append(("batch %d/%d" % (b, batches), spec))

    for label, spec in schedule:
        bc, br = len(gen.GEN_CASES), len(gen.GEN_ROLES)
        gen.generate(spec)
        all_cases.extend(gen.GEN_CASES[bc:])
        all_roles.extend(gen.GEN_ROLES[br:])
        jsonl_write("CASES.jsonl", all_cases)
        jsonl_write("ROLE-CANDIDATES.jsonl", all_roles)
        print("%s -> %d cases / %d roles" % (label, len(all_cases), len(all_roles)))
        run([sys.executable, "validate.py"],
            {"EXPECT_CASES": str(len(all_cases)), "EXPECT_ROLES": str(len(all_roles))})
        print("%s validation gate: PASS" % label)

    print("FINAL: %d cases / %d roles - all batch gates passed" % (len(all_cases), len(all_roles)))


if __name__ == "__main__":
    main()
