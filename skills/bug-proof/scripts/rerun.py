#!/usr/bin/env python3
"""Rerun bug reproductions in clean copies of the code, before and after a change.

A proof is a directory <proofs>/<id>/ holding proof.json, the reproduction
file(s) it names and, once the cause is known, a trial change as trial.patch:

  {"id": "B1", "title": "refund of a partly shipped order refunds everything",
   "files": [{"path": "tests/test_repro_b1.py", "src": "test_repro_b1.py"}],
   "cmd": "python3 -m unittest tests.test_repro_b1",
   "expect": "AssertionError: 100.0 != 40.0",
   "base_absent_text": null, "patch": "trial.patch",
   "check_cmd": "python3 -m unittest discover -s tests", "timeout": 300,
   "env": {"PYTHONPATH": "{tree}/src"},
   "kind": "regression", "expected": "40.00", "actual": "100.00",
   "source": "docs/refunds.md:12 'only unshipped lines are refunded'",
   "path": ["api/refunds.py:31 create", "models/order.py:112 refundable_amount"],
   "fails_at": "services/refund.py:58", "cause": "...", "impact": "...",
   "got_through": "...", "prevent": {"test": "...", "guard": "..."},
   "siblings": [{"at": "services/invoice.py:40", "note": "..."}]}

- files: src is next to proof.json; path is where it goes in the code, relative
  to the repository root. An empty list means cmd runs a test the code already
  has.
- cmd runs from the root of the copy and must exit non-zero when the bug is
  there. expect is text that the failing output must contain: the assertion or
  error that shows the wrong behaviour, never a generic word. "TIMEOUT" means
  the bug is a hang and the run must time out.
- base_absent_text: text the output on the base shows when the code under test
  does not exist there yet (for example "cannot import name 'refund'").
- patch: the trial change, made with `git diff` in a copy from `tree`. With it
  applied, cmd must pass. It may change only the code under test, never a test.
  check_cmd runs the covering tests with the trial change and must pass too.
  Where no test covers the code, write "none: " and the reason.
- {tree} and {repo} in cmd, check_cmd and env values are replaced by paths.
- The fields from "kind" on are not used to run anything. `check` counts
  them and `report` prints them.

Usage:
  rerun.py tree    --repo DIR --rev REV|WORKTREE --out DIR [--link PATH]...
  rerun.py reset   --tree DIR
  rerun.py check   --proofs DIR [--only ID,ID]
  rerun.py run     --repo DIR --head REV|WORKTREE --base REV|none --proofs DIR
                   --work DIR [--only ID,ID] [--repeat 2] [--timeout 300]
                   [--link PATH]...
  rerun.py recheck --repo DIR [--rev WORKTREE] --proofs DIR --work DIR
                   [--only ID,ID] [--link PATH]...
  rerun.py report  --proofs DIR [--only ID,ID]

`tree` makes a clean copy of the code at a commit, or of the working tree as
it is (tracked and untracked files, not ignored ones). The copy is its own
small git repository, so `git diff` inside it gives the trial change. --link
symlinks a path git ignores (node_modules, .venv) from the repository.

`reset` puts a copy made by `tree` back as it was: edits are undone and new
files are removed. It refuses any directory this script did not make.

`run` makes two clean copies in --work (rerun-head, rerun-base), or restores
the ones a run on the same commits left there. For each proof
it runs cmd --repeat times on the head, once on the base, and once on the head
with the trial change, restoring the copy after each. It writes result.json and
the full output of every run into the proof's directory.

`recheck` runs the cmd of every proof that `run` reproduced, once, on the code
as it is now, and says which bugs are fixed.

`report` prints one entry per proof from proof.json and result.json.

The user's repository is only read. Its `git status` is compared before and
after: exit code 3 means it changed during the run. Exit code 1 means a proof
file is not usable. Standard library only.
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

MARKER = "bug-proof-tree"
TAIL_LINES = 15
MAX_SAVED = 200_000
GENERIC = {"error", "failed", "fail", "failure", "assertionerror", "traceback",
           "exception", "panic", "fatal", "not ok", "false", "true", "none"}
SETUP_MARKERS = ["ModuleNotFoundError", "ImportError", "SyntaxError", "IndentationError",
                 "Cannot find module", "cannot find package", "could not compile",
                 "No such file or directory", "command not found", "Ran 0 tests",
                 "no tests ran", "no test files"]
RUN_FIELDS = ["id", "title", "files", "cmd", "expect"]
BUG_FIELDS = ["kind", "expected", "actual", "source", "path", "fails_at", "cause",
              "impact", "got_through", "prevent", "patch", "check_cmd"]
TEST_PATH = re.compile(r"(^|/)(tests?|specs?|__tests__)/|(^|/)test_[^/]*$|[._-](test|spec)\.[^/]*$|_test\.[^/]*$")


def die(msg, code=1):
    print(msg, file=sys.stderr)
    sys.exit(code)


def git(args, cwd, env=None, check=True):
    r = subprocess.run(["git"] + args, cwd=cwd, env=env, capture_output=True, text=True)
    if check and r.returncode != 0:
        die(f"git {' '.join(args)} failed in {cwd}:\n{r.stderr.strip()}")
    return r


def scratch_git(args, tree, check=True):
    quiet = ["-c", "user.name=bug-proof", "-c", "user.email=bug-proof@localhost",
             "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
             "-c", "core.autocrlf=false"]
    return git(quiet + args, tree, check=check)


def is_our_tree(path):
    return os.path.isfile(os.path.join(path, ".git", MARKER))


def repo_state(repo):
    head = git(["rev-parse", "HEAD"], repo, check=False).stdout.strip()
    return head + "\n" + git(["status", "--porcelain"], repo).stdout


def resolve(repo, rev):
    if rev == "WORKTREE":
        return rev
    r = git(["rev-parse", "--verify", "--quiet", rev + "^{commit}"], repo, check=False)
    if r.returncode != 0:
        die(f"not a commit in {repo}: {rev}")
    return r.stdout.strip()


def make_tree(repo, rev, out, links, reuse=False):
    """Make a clean copy of the code at rev (or of the working tree) in out."""
    repo, out = os.path.realpath(repo), os.path.realpath(out)
    if out == repo or repo.startswith(out + os.sep):
        die(f"refusing: {out} is the repository or contains it")
    if os.path.lexists(out):
        if is_our_tree(out):
            with open(os.path.join(out, ".git", MARKER), encoding="utf-8") as f:
                same = f.read() == f"{repo}\n{rev}\n"
            if reuse and same and rev != "WORKTREE":
                reset_tree(out)
                return out
            shutil.rmtree(out)
        elif os.path.isdir(out) and not os.listdir(out):
            os.rmdir(out)
        else:
            die(f"refusing: {out} exists and was not made by this script")
    os.makedirs(out)
    if rev == "WORKTREE":
        names = git(["ls-files", "-z", "--cached", "--others", "--exclude-standard"], repo).stdout
        for name in [n for n in names.split("\0") if n]:
            src, dst = os.path.join(repo, name), os.path.join(out, name)
            if os.path.islink(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.symlink(os.readlink(src), dst)
            elif os.path.isfile(src):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
    else:
        fd, index = tempfile.mkstemp(prefix="bug-proof-index-")
        os.close(fd)
        os.remove(index)
        env = dict(os.environ, GIT_INDEX_FILE=index)
        try:
            git(["read-tree", rev], repo, env=env)
            git(["checkout-index", "-a", "-f", "--prefix=" + out + os.sep], repo, env=env)
        finally:
            if os.path.exists(index):
                os.remove(index)
    for link in links or []:
        src, dst = os.path.join(repo, link), os.path.join(out, link)
        if not os.path.lexists(src):
            print(f"note: --link {link} is not in the repository, skipped")
        elif os.path.lexists(dst):
            print(f"note: --link {link} is already in the copy, skipped")
        else:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.symlink(src, dst)
    git(["init", "-q"], out)
    scratch_git(["add", "-A", "-f"], out)
    scratch_git(["commit", "-q", "--allow-empty", "--no-verify", "-m", f"copy of {rev}"], out)
    with open(os.path.join(out, ".git", MARKER), "w", encoding="utf-8") as f:
        f.write(f"{repo}\n{rev}\n")
    return out


def reset_tree(tree):
    if not is_our_tree(tree):
        die(f"refusing: {tree} was not made by this script")
    scratch_git(["checkout", "-q", "--", "."], tree)
    scratch_git(["clean", "-fdq"], tree)
    left = scratch_git(["status", "--porcelain"], tree).stdout.strip()
    if left:
        die(f"could not restore {tree}:\n{left}")


def run_cmd(cmd, tree, timeout, env):
    """Run cmd in its own process group: (exit code or None on timeout, seconds, output)."""
    t0 = time.monotonic()
    p = subprocess.Popen(cmd, shell=True, cwd=tree, env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, start_new_session=True)
    try:
        out, _ = p.communicate(timeout=timeout)
        code = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, _ = p.communicate()
        code = None
    except BaseException:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        raise
    return code, round(time.monotonic() - t0, 2), out.decode("utf-8", "replace")


def tail(text):
    return "\n".join(text.splitlines()[-TAIL_LINES:])


def save(pdir, name, text):
    with open(os.path.join(pdir, name), "w", encoding="utf-8") as f:
        f.write(text[-MAX_SAVED:])


def load_proofs(proofs, only):
    if not os.path.isdir(proofs):
        die(f"no proofs directory: {proofs}")
    wanted = set(only.split(",")) if only else None
    found = []
    def natural(name):
        return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]
    for name in sorted(os.listdir(proofs), key=natural):
        pfile = os.path.join(proofs, name, "proof.json")
        if not os.path.isfile(pfile) or (wanted and name not in wanted):
            continue
        try:
            with open(pfile, encoding="utf-8") as f:
                proof = json.load(f)
        except ValueError as e:
            proof = {"id": name, "_broken": f"proof.json is not valid JSON: {e}"}
        proof["_dir"] = os.path.join(proofs, name)
        proof.setdefault("id", name)
        found.append(proof)
    if not found:
        die(f"no proof.json found under {proofs}")
    return found


def run_problems(proof):
    """What stops this proof from being run."""
    if proof.get("_broken"):
        return [proof["_broken"]]
    problems = [f"missing {k}" for k in RUN_FIELDS if not proof.get(k) and k != "files"]
    if not isinstance(proof.get("files"), list):
        problems.append("files must be a list (empty when an existing test is the reproduction)")
    if problems:
        return problems
    if proof["id"] != os.path.basename(proof["_dir"]):
        problems.append(f"id {proof['id']} differs from its directory name")
    expect = proof["expect"].strip()
    if expect != "TIMEOUT" and (len(expect) < 8 or expect.lower().rstrip(":") in GENERIC):
        problems.append(f"expect is too generic to tell this failure from another: {expect!r}")
    for item in proof["files"]:
        path, src = item.get("path", ""), item.get("src", "")
        if not path or os.path.isabs(path) or ".." in path.split("/"):
            problems.append(f"file path must be relative and inside the code: {path!r}")
        if not src or not os.path.isfile(os.path.join(proof["_dir"], src)):
            problems.append(f"reproduction file not found next to proof.json: {src!r}")
    patch = proof.get("patch")
    if patch:
        ppath = os.path.join(proof["_dir"], patch)
        if not os.path.isfile(ppath):
            problems.append(f"patch not found: {patch}")
        else:
            touched = {loc["file"] for loc in patch_locations(ppath)}
            mine = touched & {item.get("path") for item in proof["files"]}
            if mine:
                problems.append(f"the trial change edits the reproduction itself: {sorted(mine)}")
            tests = sorted(t for t in touched - mine if TEST_PATH.search(t))
            if tests:
                problems.append(f"the trial change edits a test: {tests}. It may only change the code under test")
    return problems


def missing_bug_fields(proof):
    missing = []
    for k in BUG_FIELDS:
        v = proof.get(k)
        if not v or (k == "prevent" and not (isinstance(v, dict) and v.get("test") and v.get("guard"))):
            missing.append(k)
    return missing


def patch_locations(ppath):
    """Lines of the current code that the trial change edits, from a unified diff."""
    locs, cur, old, in_hunk, replacing = [], None, 0, False, False
    with open(ppath, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("diff --git "):
                cur, in_hunk = None, False
            elif not in_hunk and line.startswith("+++ "):
                name = line[4:].strip().split("\t")[0]
                cur = None if name == "/dev/null" else re.sub(r"^b/", "", name)
                if cur:
                    locs.append({"file": cur, "lines": [], "after": []})
            elif line.startswith("@@") and cur:
                old, in_hunk, replacing = int(re.match(r"@@ -(\d+)", line).group(1)), True, False
            elif in_hunk and cur and line[:1] == "-":
                locs[-1]["lines"].append(old)
                old, replacing = old + 1, True
            elif in_hunk and cur and line[:1] == "+":
                if not replacing and old - 1 not in locs[-1]["after"]:
                    locs[-1]["after"].append(old - 1)
            elif in_hunk and cur and line[:1] == " ":
                old, replacing = old + 1, False
    return locs


def ranges(nums):
    out, nums = [], sorted(set(nums))
    for n in nums:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return [str(a) if a == b else f"{a}-{b}" for a, b in out]


def fix_here(ppath):
    parts = []
    for loc in patch_locations(ppath):
        parts += [f"{loc['file']}:{r}" for r in ranges(loc["lines"])]
        parts += [f"{loc['file']}: add after line {n}" for n in sorted(set(loc["after"]))]
    return parts


def fill(text, tree, repo):
    return text.replace("{tree}", tree).replace("{repo}", repo)


def proof_env(proof, tree, repo):
    env = dict(os.environ, BUG_PROOF_TREE=tree, PYTHONDONTWRITEBYTECODE="1")
    for k, v in (proof.get("env") or {}).items():
        env[k] = fill(str(v), tree, repo)
    return env


def place(proof, tree):
    for item in proof["files"]:
        dst = os.path.join(tree, item["path"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(proof["_dir"], item["src"]), dst)


def judge(code, out, expect):
    if code is None:
        return "fails" if expect == "TIMEOUT" else "timeout"
    if code == 0:
        return "passes"
    return "fails" if expect != "TIMEOUT" and expect in out else "other failure"


def one_run(proof, tree, repo, timeout, name):
    code, secs, out = run_cmd(fill(proof["cmd"], tree, repo), tree, timeout,
                              proof_env(proof, tree, repo))
    save(proof["_dir"], name, out)
    return {"outcome": judge(code, out, proof["expect"]), "exit": code,
            "seconds": secs, "output": name, "tail": tail(out)}, out


def run_proof(proof, head_tree, base_tree, repo, args, checks):
    pdir, timeout = proof["_dir"], proof.get("timeout") or args.timeout
    res = {"id": proof["id"], "notes": []}
    # The head, several times.
    reset_tree(head_tree)
    place(proof, head_tree)
    runs = []
    for i in range(1, args.repeat + 1):
        r, out = one_run(proof, head_tree, repo, timeout, f"out-head-{i}.txt")
        runs.append(r)
        if r["outcome"] == "fails":
            seen = [m for m in SETUP_MARKERS if m in out and m not in proof["expect"]]
            if seen:
                res["notes"].append(f"head output also shows {', '.join(seen)}: "
                                    "check this is not a setup failure")
    outcomes = {r["outcome"] for r in runs}
    res["head_runs"] = runs
    res["head"] = runs[0]["outcome"] if len(outcomes) == 1 else "flaky"
    # The head with the trial change.
    res["patch"], res["check"] = "none", "none"
    patch = proof.get("patch")
    if patch and res["head"] == "fails":
        ppath = os.path.join(pdir, patch)
        res["fix_here"] = fix_here(ppath)
        applied = scratch_git(["apply", "--whitespace=nowarn", ppath], head_tree, check=False)
        if applied.returncode != 0:
            res["patch"] = "does not apply"
            res["notes"].append(applied.stderr.strip()[-300:])
        else:
            r, _ = one_run(proof, head_tree, repo, timeout, "out-patched.txt")
            res["patched_run"] = r
            res["patch"] = "fixes" if r["outcome"] == "passes" else "does not fix"
            check_cmd = proof.get("check_cmd") or ""
            if check_cmd.startswith("none:"):
                res["check"] = "none exist: " + check_cmd[5:].strip()
            elif check_cmd and res["patch"] == "fixes":
                env = proof_env(proof, head_tree, repo)
                code, secs, out = run_cmd(fill(check_cmd, head_tree, repo), head_tree, timeout, env)
                save(pdir, "out-check.txt", out)
                res["check"] = "pass" if code == 0 else "fail"
                res["check_run"] = {"exit": code, "seconds": secs, "tail": tail(out)}
                if code != 0:
                    key = (check_cmd, json.dumps(proof.get("env") or {}, sort_keys=True))
                    if key not in checks:
                        reset_tree(head_tree)
                        c, _, _ = run_cmd(fill(check_cmd, head_tree, repo), head_tree, timeout, env)
                        checks[key] = c
                    if checks[key] != 0:
                        res["check"] = "fail without the trial change too"
    reset_tree(head_tree)
    # The base, once.
    if base_tree is None:
        res["base"] = "skipped"
    else:
        reset_tree(base_tree)
        place(proof, base_tree)
        r, out = one_run(proof, base_tree, repo, timeout, "out-base.txt")
        res["base_run"] = r
        absent = proof.get("base_absent_text")
        if r["outcome"] == "fails":
            res["base"] = "same failure"
        elif r["outcome"] == "other failure" and absent and absent in out:
            res["base"] = "absent"
        else:
            res["base"] = r["outcome"]
        reset_tree(base_tree)
    res["verdict"], res["origin"] = verdict(res)
    res["missing_fields"] = missing_bug_fields(proof)
    return res


def verdict(res):
    origin = {"passes": "introduced by the change",
              "same failure": "already there before the change",
              "absent": "in code the change adds",
              "skipped": "no base to compare with"}.get(res["base"], "base unclear: " + res["base"])
    if res["head"] != "fails":
        return "NOT REPRODUCED", "-"
    if res["patch"] != "fixes":
        return "REPRODUCED, CAUSE NOT SHOWN", origin
    if res["check"] == "fail":
        return "REPRODUCED, TRIAL CHANGE BREAKS TESTS", origin
    return "PROVEN", origin


def write_result(proof, res):
    with open(os.path.join(proof["_dir"], "result.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
        f.write("\n")


def line_for(res):
    runs = res.get("head_runs", [])
    count = f" {sum(1 for r in runs if r['outcome'] == 'fails')}/{len(runs)}" if runs else ""
    bits = [f"head {res.get('head', '-')}{count}", f"base {res.get('base', '-')}",
            f"trial change {res.get('patch', '-')}", f"covering tests {res.get('check', '-')}"]
    missing = res.get("missing_fields")
    if missing:
        bits.append("missing fields: " + ",".join(missing))
    return f"{res['id']}: {res['verdict']} ({res.get('origin', '-')}) | " + " | ".join(bits)


def cmd_tree(args):
    repo = os.path.realpath(args.repo)
    rev = resolve(repo, args.rev)
    before = repo_state(repo)
    out = make_tree(repo, rev, args.out, args.link)
    print(f"copy of {rev} at {out}")
    guard(repo, before)


def cmd_reset(args):
    reset_tree(os.path.realpath(args.tree))
    print(f"restored {args.tree}: tracked files are as copied, and new files are removed")


def guard(repo, before):
    if repo_state(repo) != before:
        die(f"STOP: `git status` of {repo} changed while this ran. Compare it with "
            "what it was before and tell the user.", 3)


def cmd_check(args):
    bad = 0
    for proof in load_proofs(args.proofs, args.only):
        problems, missing = run_problems(proof), missing_bug_fields(proof)
        bad += bool(problems)
        state = "cannot run: " + "; ".join(problems) if problems else "can run"
        extra = " | missing for a bug entry: " + ",".join(missing) if missing else " | all fields present"
        print(f"{proof['id']}: {state}{extra}")
    sys.exit(1 if bad else 0)


def cmd_run(args):
    repo = os.path.realpath(args.repo)
    proofs = load_proofs(args.proofs, args.only)
    head, base = resolve(repo, args.head), None if args.base == "none" else resolve(repo, args.base)
    before = repo_state(repo)
    os.makedirs(args.work, exist_ok=True)
    head_tree = make_tree(repo, head, os.path.join(args.work, "rerun-head"), args.link, reuse=True)
    base_tree = (make_tree(repo, base, os.path.join(args.work, "rerun-base"), args.link, reuse=True)
                 if base else None)
    checks, bad = {}, 0
    for proof in proofs:
        problems = run_problems(proof)
        if problems:
            bad += 1
            res = {"id": proof["id"], "verdict": "NOT RUN", "origin": "-", "notes": problems}
            print(f"{proof['id']}: NOT RUN: {'; '.join(problems)}")
        else:
            res = run_proof(proof, head_tree, base_tree, repo, args, checks)
            res["head_rev"], res["base_rev"] = head, base or "none"
            print(line_for(res))
            for note in res["notes"]:
                print(f"   note: {note}")
        write_result(proof, res)
    guard(repo, before)
    sys.exit(1 if bad else 0)


def cmd_recheck(args):
    repo = os.path.realpath(args.repo)
    proofs = load_proofs(args.proofs, args.only)
    rev = resolve(repo, args.rev)
    before = repo_state(repo)
    os.makedirs(args.work, exist_ok=True)
    tree = make_tree(repo, rev, os.path.join(args.work, "recheck"), args.link)
    for proof in proofs:
        problems = run_problems(proof)
        if problems:
            print(f"{proof['id']}: NOT RUN: {'; '.join(problems)}")
            continue
        rfile = os.path.join(proof["_dir"], "result.json")
        was = json.load(open(rfile, encoding="utf-8")).get("head") if os.path.isfile(rfile) else None
        if was != "fails":
            print(f"{proof['id']}: SKIPPED: it was never reproduced, so there is nothing to recheck")
            continue
        reset_tree(tree)
        place(proof, tree)
        r, _ = one_run(proof, tree, repo, proof.get("timeout") or args.timeout, "out-recheck.txt")
        word = {"passes": "FIXED", "fails": "STILL FAILS"}.get(r["outcome"], "LOOK: " + r["outcome"])
        print(f"{proof['id']}: {word} on {rev} | {proof.get('title', '')}")
        if word.startswith("LOOK"):
            print("   " + r["tail"].replace("\n", "\n   "))
    reset_tree(tree)
    guard(repo, before)


def cmd_report(args):
    for proof in load_proofs(args.proofs, args.only):
        pdir = proof["_dir"]
        rfile = os.path.join(pdir, "result.json")
        res = json.load(open(rfile, encoding="utf-8")) if os.path.isfile(rfile) else {}
        missing = missing_bug_fields(proof)
        listed = res.get("verdict") == "PROVEN" and not missing
        print(f"### {proof['id']}: {proof.get('title', '(no title)')}\n")
        if not res:
            print("- **Status:** NOT RUN: no result.json. Not a bug entry.\n")
            continue
        status = f"{res['verdict']}, {res.get('origin', '-')}"
        if res.get("verdict") == "PROVEN" and missing:
            status += f". NOT A BUG ENTRY: missing {', '.join(missing)}"
        print(f"- **Status:** {status}")
        if res.get("verdict") == "NOT RUN":
            print(f"- **Why:** {'; '.join(res.get('notes', []))}\n")
            continue
        runs = res.get("head_runs", [])
        failed = sum(1 for r in runs if r["outcome"] == "fails")
        proof_line = (f"on the change ({res.get('head_rev', '?')[:12]}) the reproduction fails in "
                      f"{failed} of {len(runs)} runs with `{proof.get('expect')}`. "
                      f"On the base ({res.get('base_rev', '?')[:12]}): {res.get('base')}. "
                      f"Trial change: {res.get('patch')}. Covering tests with it: {res.get('check')}.")
        print(f"- **Proof:** {proof_line}")
        for note in res.get("notes", []):
            print(f"- **Note:** {note}")
        if proof.get("impact"):
            print(f"- **Impact:** {proof['impact']}")
        print("- **Reproduce:**")
        step = 0
        for item in proof.get("files", []):
            step += 1
            print(f"  {step}. Create `{item['path']}` with the content under \"Reproduction\" below.")
        env = " ".join(f"{k}={v}" for k, v in (proof.get("env") or {}).items())
        print(f"  {step + 1}. From the repository root, run: `{(env + ' ' if env else '')}{proof.get('cmd')}`")
        print(f"  {step + 2}. It fails with: `{proof.get('expect')}`")
        if proof.get("expected"):
            print(f"- **Expected:** {proof['expected']} · **Actual:** {proof.get('actual', '?')}"
                  f" · **Says so:** {proof.get('source', 'MISSING')}")
        if proof.get("path"):
            print("- **Path:** " + " → ".join(proof["path"]))
        if proof.get("fails_at"):
            print(f"- **Fails at:** {proof['fails_at']}")
        if proof.get("cause"):
            print(f"- **Cause:** {proof['cause']}")
        if res.get("fix_here"):
            print("- **Fix here:** " + "; ".join(res["fix_here"]) + " (the trial change below)")
        if proof.get("got_through"):
            print(f"- **Got through because:** {proof['got_through']}")
        prevent = proof.get("prevent") or {}
        if isinstance(prevent, dict) and prevent:
            print(f"- **Prevent:** test: {prevent.get('test', 'MISSING')} · guard: {prevent.get('guard', 'MISSING')}")
        for sib in proof.get("siblings") or []:
            print(f"- **Same mistake, not proven:** {sib.get('at')}: {sib.get('note', '')}")
        for item in proof.get("files", []):
            src = os.path.join(pdir, item.get("src", ""))
            if os.path.isfile(src):
                body = open(src, encoding="utf-8", errors="replace").read().rstrip()
                print(f"\nReproduction, `{item['path']}`:\n\n````\n{body}\n````")
        if listed and proof.get("patch"):
            body = open(os.path.join(pdir, proof["patch"]), encoding="utf-8", errors="replace").read().rstrip()
            print(f"\nTrial change (a suggestion, not applied to your code):\n\n````diff\n{body}\n````")
        print()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    def common(p, repo=True):
        if repo:
            p.add_argument("--repo", required=True)
            p.add_argument("--link", action="append", default=[])
        return p

    t = common(sub.add_parser("tree"))
    t.add_argument("--rev", required=True)
    t.add_argument("--out", required=True)
    z = sub.add_parser("reset")
    z.add_argument("--tree", required=True)
    c = sub.add_parser("check")
    r = common(sub.add_parser("run"))
    r.add_argument("--head", required=True)
    r.add_argument("--base", required=True)
    r.add_argument("--repeat", type=int, default=2)
    k = common(sub.add_parser("recheck"))
    k.add_argument("--rev", default="WORKTREE")
    p = sub.add_parser("report")
    for x in (c, r, k, p):
        x.add_argument("--proofs", required=True)
        x.add_argument("--only")
    for x in (r, k):
        x.add_argument("--work", required=True)
        x.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()
    {"tree": cmd_tree, "reset": cmd_reset, "check": cmd_check, "run": cmd_run,
     "recheck": cmd_recheck, "report": cmd_report}[args.command](args)


if __name__ == "__main__":
    main()
