# sdlc-fast-pi

[`sdlc-fast`](../sdlc-fast/) with three roles reassigned: the **architect** runs on Fable, and the **engineer** (coder) and **tester** are the [pi coding agent](https://pi.dev) installed on your machine, driven through its CLI. The reviewer, final reviewer, security reviewer and skeptics stay Claude agents, so a different model reads everything pi writes before it merges.

Everything else is sdlc-fast: parallel lanes in git worktrees, targeted tests in verify, delta fix rounds, the full suite once per iteration, flaky tests quarantined, MINORs sent to the backlog, and every phase timed.

## When to use it

- You want sdlc-fast, but with the coding and testing done by pi, for example on a local model or a provider you've set up in pi.
- You want the design settled by the strongest Claude model, and the volume work done somewhere cheaper.
- Not for: a machine without `pi` on `PATH`, or a pi model too weak to follow a long brief and write a report file. The setup smoke run catches the first case. The contract checks catch the second, but a weak model costs fix rounds.

## Usage

```
/sdlc-fast-pi [description of the work] [options]
```

All of sdlc-fast's options work, except that `--models` now covers only the Claude roles. Added options:

| Option | What it does |
|---|---|
| `--models <role>=<model>,…` | Claude roles only: `architect` (default `fable`), `reviewer` (`opus`), `light-reviewer` (`sonnet`), `final-reviewer`, `security-reviewer`, `skeptic` (`opus`) |
| `--pi-model <pattern>` | pi model for the engineer and tester, e.g. `anthropic/claude-sonnet-5-5` or `omlx/Qwen3.8-Flash-Next-oQ8e-mtp`. Or per role: `engineer=<pattern>,tester=<pattern>`. Default: pi's own default |
| `--pi-thinking <level>` | pi thinking level for both pi roles (`off` … `max`). Default: pi's own |
| `--pi-timeout <minutes>` | Longest a single pi run may take before it's stopped. Default 45 |
| `--pi-idle <minutes>` | Stops a pi run that has shown no activity for this long. Default 15; `0` turns it off. Keep it above the longest single command pi runs, such as your targeted tests |

Examples:

```
/sdlc-fast-pi add CSV export, saved filters and an audit log to the admin area
/sdlc-fast-pi --lanes 1 --pi-thinking high fix the retry logic in the sync worker
/sdlc-fast-pi --spec docs/tickets/search.md --pi-model engineer=omlx/Qwen3.8-Flash-Next-oQ8e-mtp,tester=anthropic/claude-sonnet-5-5
```

## How pi is run

Each engineer or tester turn is one `pi -p` run through [`scripts/pi-run.sh`](scripts/pi-run.sh), in the background:

- The brief is written to a file under `<work dir>/pi/briefs/`, so there's a record of what pi was told.
- Each lane's engineer and tester has a named pi session (`<slug>-<NNx>-engineer`), so fix rounds continue with the context they already have. Resuming works from any folder, so after a merge the engineer can keep its session in the main checkout.
- Runs that go over `--pi-timeout`, or show no activity for `--pi-idle` minutes, are stopped, along with any commands pi started. Each run ends with `PI_RUN: exit=… duration=… report=present|unchanged|missing` and the `git status` of the working path, without the work directory's own files.
- The driver compares that `git status` with what pi reported. If the engineer's changed-file list doesn't match it, or the tester changed anything other than test files, the run is sent back, and the tester's non-test changes are restored first.
- Session files, briefs and logs live in `<work dir>/pi/`, which has its own `.gitignore`.

## What's different from sdlc-fast

| | sdlc-fast | sdlc-fast-pi |
|---|---|---|
| Architect | `opus` (`fable` only through `--models`) | `fable` |
| Engineer | Claude `sonnet` | pi |
| Tester | Claude `sonnet` | pi |
| Light verify | One `sonnet` verifier both reviews and tests | A `sonnet` reviewer plus the pi tester; there is no verifier role |
| Stuck after two fix rounds | A fresh `opus` engineer | A fresh pi engineer at its highest thinking level; never a Claude engineer unless you say so |
| Setup | — | Checks `pi --version` and models, and does a smoke run in which pi runs a command and writes a file. Stops if pi doesn't work |
| Lanes by default | 3 | 3, or 2 when pi's model runs on a local server; adjusted at each retro from the measured pi times |
| Resuming in a new session | Agents start fresh from the files on disk | pi engineers and testers continue their saved sessions |

If pi's model runs on a local server, parallel lanes share it and may queue behind each other. The skill starts with 2 lanes in that case and tells you so. After each iteration it compares pi's times for lanes that ran together and lanes that ran alone, and moves to 1 or 3 lanes accordingly. Pass `--lanes` to set it yourself.

## Safety

Everything in [sdlc-fast's safety section](../sdlc-fast/README.md#safety) applies. Also:

- pi runs with its full tool set (read, bash, edit, write, grep, find, ls) and no sandbox. Its changes are checked after every run, but it can do anything your shell can. Run it on a model you trust with your repository.
- pi is run with `--no-approve`, pi's flag for not trusting project-local files. The project's `AGENTS.md` and `CLAUDE.md` are still read, so pi follows the same project rules as the Claude agents.
- If pi can't run, the skill stops. It doesn't put a Claude agent in a pi role unless you say so.

## Files

| File | What it is |
|---|---|
| `SKILL.md` | The instructions Claude follows |
| `scripts/pi-run.sh` | Runs one pi turn: sessions, timeout, stall guard, report check, changed files |
| `references/roles.md` | Role briefs and output contracts, including pi notes and light-verify reviewer mode |
| `references/templates.md` | Templates for the work-directory files, with the pi section in `state.md` |
| `references/languages/` | Python and TypeScript references, and a template for adding a language |

## Related skills

- [`sdlc-fast`](../sdlc-fast/) - the same loop with Claude in every role.
- [`sdlc-loop`](../sdlc-loop/) - the one-slice-at-a-time version.
