# claude-skills

Skills for [Claude Code](https://claude.com/claude-code) that review, clean up and strengthen code, take work from an idea to a release-ready branch, and sharpen the prompt you start from. Each skill is a folder under `skills/` with a `SKILL.md` that Claude follows and a `README.md` for people.

## Skills

### Build

| Skill | What it does |
|---|---|
| [`sdlc-loop`](skills/sdlc-loop/) | Runs the whole lifecycle as an iterative multi-agent loop (requirements, design, plan, build, review and test, integrate, retro) until every acceptance criterion is verified. |
| [`sdlc-fast`](skills/sdlc-fast/) | The same loop tuned for wall-clock time: parallel lanes in worktrees, targeted tests, delta fix rounds. |
| [`sdlc-fast-pi`](skills/sdlc-fast-pi/) | sdlc-fast with a Fable architect, and the locally installed pi coding agent as engineer and tester. |

### Review

| Skill | What it does |
|---|---|
| [`deep-review`](skills/deep-review/) | Reconstructs a change's intent, reviews it through independent lenses, and reports only verified bugs and risks. |
| [`pr-review`](skills/pr-review/) | Works out what a PR does from the code, then asks: could it be simpler, which cases does it miss, does it fit the codebase? |
| [`guided-review`](skills/guided-review/) | Guides you through reviewing a change unit by unit, most important first, so you read every hunk and see the problems in it. |
| [`bug-proof`](skills/bug-proof/) | Finds the bugs in a change and reports only those proven by a reproduction that ran, each with its cause, the lines to fix and how to prevent it. Then proposes rules for `AGENTS.md` so the same kind isn't written again. |

### Improve

| Skill | What it does |
|---|---|
| [`deslop`](skills/deslop/) | Finds and removes AI slop (narrating comments, defensive overkill, reinvented helpers, fake implementations) judged against the codebase's own style. |
| [`conventions`](skills/conventions/) | Measures how the codebase is actually written and records it in `docs/conventions.md`, with counts and exemplars. |
| [`code-style`](skills/code-style/) | Sets one coding style for a project (readable, simple, classes only where they earn it, tests written one way) in `AGENTS.md`, so every coding agent follows it. Then checks code against it, and against the lessons `bug-proof` recorded, or fixes code that breaks it. |
| [`test-strength`](skills/test-strength/) | Mutation-tests the code and writes tests, from the requirements, for the bugs the tests miss. |
| [`hotspots`](skills/hotspots/) | Ranks the files that cost the most to change and refactors them in small, behavior-preserving steps. |
| [`error-paths`](skills/error-paths/) | Tests what happens on timeouts, bad responses, partial failure, races and clock edges, and fixes the handling. |
| [`dep-hygiene`](skills/dep-hygiene/) | Cleans up vulnerable, unused, missing, overlapping and outdated dependencies, and internal import boundaries. |
| [`perf-pass`](skills/perf-pass/) | Benchmarks, profiles and fixes slow code, keeping only changes that measure faster with the same output. |

### Prompts

| Skill | What it does |
|---|---|
| [`prompt-improve`](skills/prompt-improve/) | Turns a rough prompt into one that stands on its own, and points out what it misses, the issues in it and the angles it doesn't take. A build idea becomes requirements, system design, implementation and end-to-end tests; a research question becomes rounds that add what is missing and connect the findings. |

## How they behave

All of them:

- **Nothing is pushed, and no PR is opened or commented on,** unless you ask.
- **No tool is installed without asking.** Checks run with what is already installed, and a missing tool is reported.
- **Code is run only when it is yours.** A pull request from a fork is read, not run.
- **Each run ends with a report or wrap-up** that says what was done, what wasn't, and what is left for you.

The build skills (`sdlc-loop`, `sdlc-fast`, `sdlc-fast-pi`):

- **Commit locally as they go,** on `sdlc/<slug>` if you start on the default branch, else on the branch you are on.
- **Pause for your approval** of the requirements and of the design. `--auto` skips those two pauses and records the assumptions it made.
- **Keep their work files in the repository,** under `docs/sdlc/<slug>/`, left out of commits until you say otherwise.

The review skills (`deep-review`, `pr-review`, `guided-review`, `bug-proof`):

- **Are read-only.** They edit nothing, and never switch your branch or stash.
- **Verify every finding** against the code before reporting it.
- **Keep their work files in a scratch directory,** outside your repository.

One exception among the review skills. `bug-proof` runs code: it writes a test for each suspected bug and runs it in copies of your code inside its scratch directory, before and after the change. Your code is still only read. At the end it proposes rules for `AGENTS.md`, one per kind of bug found, and adds them only after you say yes.

The improve skills:

- **Commit nothing.** Changes are left uncommitted for you to review, and your branch is never switched, stashed or reset.
- **Wait for you to approve a plan** before editing. `--auto` skips the wait for the routine, behavior-preserving part only. A behavior-changing fix always needs its own yes.
- **Verify every finding** before it goes in the plan.
- **Apply fixes in small batches,** with tests before and after, and revert a batch that breaks something.
- **Keep their work files in a scratch directory,** outside your repository.

Three exceptions among the improve skills. `conventions` has no plan step: it writes `docs/conventions.md`, adds a pointer to it in an existing `CLAUDE.md`, and asks you only about the areas where the code disagrees with itself. `dep-hygiene` downloads the dependency versions in its plan once you approve it. `code-style` writes a marked section in `AGENTS.md` and an import line in `CLAUDE.md`, after you approve the text. It has no `--auto`, and keeps no work files beyond copies of the files it changes.

`prompt-improve` reads, asks at most a few questions, and shows a prompt. It edits nothing, and the work the prompt describes starts only when you say so.

## Install

Link the skills you want into your personal skills folder:

```bash
git clone git@github.com:hanyang-tech/claude-skills.git
```

```bash
for s in claude-skills/skills/*/; do ln -s "$PWD/$s" ~/.claude/skills/; done
```

Or link one at a time:

```bash
ln -s "$PWD/claude-skills/skills/deslop" ~/.claude/skills/deslop
```

Then call a skill with `/<name>` in Claude Code, or ask for what it does in your own words.
