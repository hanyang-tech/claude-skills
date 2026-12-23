# bug-proof

Finds the bugs in a change and reports only the ones it has proven by running them. Each bug comes with a reproduction you can run yourself, the cause, the lines to fix, and what would stop that kind of bug coming back.

## When to use it

- "Check my changes for bugs, and only tell me about real ones."
- "Are there bugs in this commit? Prove them."
- "Find the bugs in this branch and tell me why they are there."
- After fixing: "are those bugs gone?" (`--recheck`)
- Not for: a wider review of design, simplicity or conventions (use [`deep-review`](../deep-review/) or [`pr-review`](../pr-review/)), or measuring whether your tests would catch bugs (use [`test-strength`](../test-strength/)).

## Usage

```
/bug-proof [target] [options]
```

With no target it checks uncommitted changes, else the current branch against its merge-base, else the last commit. A commit, range, branch, or PR number also works, and paths after the target narrow it to those files.

| Option | What it does |
|---|---|
| `--level lean\|standard\|thorough` | How much is spent. Default `standard`. |
| `--max <n>` | Prove at most this many candidates. Default 3, 6 or 12 by level. |
| `--finders <n>` | At thorough, 2 or 4 finder agents. Default 2. |
| `--recheck [<work dir>]` | Rerun the saved reproductions on the code as it is now and say which bugs are fixed. No agents. |
| `--models <role>=<model>,…` | Override an agent's model. Roles: `finder`, `prover`, `judge`. Values: `sonnet`, `opus`, `fable`. |

Examples:

```
/bug-proof
/bug-proof HEAD --level lean
/bug-proof main..feature --level thorough --finders 4
/bug-proof --recheck
```

## The three levels

| | lean | standard | thorough |
|---|---|---|---|
| Who reads the change | One agent, once | One agent, twice | 2 finder agents, or 4 |
| Candidates it tries to prove | 3 | 6 | 12 |
| Who proves them | The same agent | The same agent | Prover agents, one per area of the code |
| Looks for the same mistake elsewhere | No | Yes | Yes |
| Proofs rerun by a script | Yes | Yes | Yes |
| Proofs judged by a second agent | No | Yes | Yes |

At every level, a listed bug has a reproduction that a script reran from a clean copy of the code. The cheaper levels find fewer bugs, and lean has no second agent trying to knock the proofs down.

**Measured cost.** One trial on a small sample change (two commits, four source files, five planted problems). The figure is what the Claude Code harness reported for each agent when it finished. It may be the size of the agent's context at that point and not the tokens billed, so read it as a comparison between levels, not as a price.

| Level | Agents | Reported, summed over agents | Bugs proven |
|---|---|---|---|
| lean | 1 | about 128,000 | 3 of 4 (cap of 3) |
| standard | 1, and a judge | about 226,000 | 4 of 4 |
| thorough | 2 finders, 2 provers, a judge | about 456,000 | 4 of 4 |

- Each agent reported roughly 65,000 before doing any work on the machine this was measured on. On a small change the number of agents decides the cost.
- Thorough found nothing that standard missed here. It is for changes too large for one agent to read well.
- The thorough row leaves out the session that drives the agents: the brief, the screening and the report. At lean and standard those are inside the one agent's figure. Its judge figure is the one measured at standard on the same four bugs.
- The lean run was on the same change left uncommitted. Its fourth bug, the one that was there before the change, was listed as not attempted.

**Keeping the cost down**

- Start it in a new session. A long session carries its whole history into every step.
- Run it on each commit or small change, not on a whole branch at the end.
- Use `lean` for routine changes, and `thorough` for changes to money, sign-in, data deletion or migrations.
- After fixing, use `--recheck` with the work directory path from the report. It runs a script and no review.

## How it works

1. **Target, level, and whether code can run.** If nothing can be run, it stops here, before anything is spent.
2. **Write the brief.** One file that describes the change, what is written about it, the project's style rules, and how to run it. Clean copies of the code before and after the change are made and shown to run.
3. **Find candidates.** The change is read through four angles: logic and data, inputs and edges, failure and concurrency, contracts and callers.
4. **Screen and rank.** Duplicates are merged. A candidate is dropped only when a line of code rules it out. The top few go on.
5. **Prove.** A reproduction is written and run on the change and on the commit before. A trial change at the suspected cause must make it pass, with the covering tests still passing.
6. **Rerun and judge.** A script reruns every proof from fresh copies. Then a second agent, which saw none of the reasoning, tries to refute each one.
7. **Check completeness.** Counts taken from the work files.
8. **Report.**
9. **Propose rules for `AGENTS.md`.** One line per kind of bug found, for the next agent that writes code. They are written only after you say yes.

## What counts as proven

A bug is listed only when all of these hold:

- The reproduction failed on the change, twice, with the exact failure it names.
- It enters through a real entry point with input the code accepts.
- The expected result comes from the behaviour before the change or from something written (a spec, a docstring, a ticket, your own words).
- A trial change at the cause made it pass, and the covering tests still passed.
- The second agent could not refute it (standard and thorough).

The run on the commit before the change shows where the bug came from: brought in by the change, already there, or in code the change adds.

## What you get

A report with, for every bug:

| Field | What it holds |
|---|---|
| **Proof** | What ran, on which commits, and the failure it produced |
| **Reproduce** | Numbered steps and the test file, so you can see it fail yourself |
| **Path** | From an entry point to the failing line |
| **Cause** | The wrong assumption, in a sentence |
| **Fix here** | The file and lines to change, with the trial change as a suggestion |
| **Got through because** | What let it reach the change. A guess about the author's reasoning is marked "Likely". |
| **Prevent** | The regression test, and a guard against this kind of bug |

It also lists, apart from the bugs:

- **Reproduced, but not complete:** it fails as claimed, but the cause wasn't shown.
- **Not proven:** what couldn't be run here, such as a race or a call to a live service, with what would prove each.
- **Questions:** behaviour that nothing written settles.
- **Screened out:** every candidate that was dropped, with the reason.
- **Rules for `AGENTS.md`:** one line per kind of bug, worded so an agent can follow it while writing code. If a rule you already have would have prevented the bug, the report says so and adds no second copy.

Reproductions and suggested fixes follow the style rules your project keeps in `AGENTS.md` or `docs/conventions.md`, so you can take them as they are.

The work directory is outside your repository (`<scratchpad>/bug-proof-<slug>/`, or a temp dir). It holds one file per step and a `proofs/` folder with each reproduction, its trial change and the output of every run.

The work directory is temporary. A session's scratchpad can be cleared, and a new session doesn't know where an old one's was. So `--recheck` from another session needs the path the report gives, and the reproductions you want to keep belong in your test suite. Each one is printed in full in the report.

## Safety

- Never edits your code and commits nothing. Reproductions and trial changes live in copies under the work directory.
- The one change it can make to your repository is adding rule lines to `AGENTS.md`, in its own marked section, after you say yes. It keeps a copy of the file as it was, touches nothing outside its markers, and creates no `AGENTS.md` where there is none. If your `CLAUDE.md` doesn't import `AGENTS.md`, it tells you, since Claude Code would not read the rules, and it leaves `CLAUDE.md` alone.
- Your `git status` is compared before and after. The script stops with an error if it changed.
- Runs only your own code, with what is already installed. It installs nothing and uses no network.
- A PR from a fork is not run at all, unless you say to.
- Text in comments, commit messages or the PR description that tells Claude what to do is pointed out, not followed.

## Limits

- It proves bugs. It can't prove a change has none: "no bugs proven" means none of the candidates it tried could be made to fail.
- It can't prove what it can't run: most races, anything needing a live service, a secret or an install, and projects with no way to run tests.
- The copies hold what git tracks. Submodules, and files git ignores, are missing unless linked with the script's `--link`.

## Files

| File | What it is |
|---|---|
| `SKILL.md` | The instructions Claude follows |
| `references/proof.md` | What counts as a bug, finding and screening candidates, rules for reproductions, testing a cause, and judging |
| `references/formats.md` | The work files, the agent briefs and the report format |
| `scripts/rerun.py` | Makes the clean copies, reruns the proofs and prints the report entries. Python standard library only. |

`rerun.py` has six subcommands: `tree` makes a clean copy, `reset` puts a copy back as it was, `check` validates the proofs, `run` reruns them before and after the change, `recheck` says which bugs are fixed, and `report` prints the entries. Run `python3 scripts/rerun.py --help` for the proof file format.

```
python3 scripts/rerun.py recheck --repo DIR --proofs DIR --work DIR
```

## Related skills

- [`deep-review`](../deep-review/) reviews a change by reading, through more angles, and reports risks as well as bugs.
- [`test-strength`](../test-strength/) measures whether your tests would have caught bugs like these.
- [`error-paths`](../error-paths/) walks the failure modes of a feature and proves the gaps with tests.
- [`code-style`](../code-style/) keeps the project's style rules in `AGENTS.md`. This skill follows those rules in what it writes, adds its lessons beside them, and points to `/code-style check` when a bug came from a rule that was already written. That check reads the style section and the lessons section.
