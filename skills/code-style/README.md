# code-style

Gives a project one coding style that every coding agent follows: readable, simple, not over-engineered, sound in its object-oriented design, and with tests written one way. You end up with a short style section in `AGENTS.md`, written for your project's language and around what the project already does. It can then check code against that section, and fix code that breaks it.

## When to use it

- "Set up a coding style for this project."
- You use more than one coding agent and want them to write the same way.
- The code does the same thing two ways, and you want one of them picked and written down.
- "Does this change follow our style?" or "Make this file follow our style."
- "How should tests be written and where do they go in this project?"
- Not for: whether the tests would catch a bug, or which code lacks tests ([`test-strength`](../test-strength/)). Not for measuring how a codebase is written, with counts and examples ([`conventions`](../conventions/)), removing AI slop ([`deslop`](../deslop/)), or finding the code most worth refactoring ([`hotspots`](../hotspots/)).

## Usage

```
/code-style
/code-style check [paths]
/code-style fix [paths]
```

| Mode | What it does |
|---|---|
| *(none)* | Sets up the style, or updates the section that is there |
| `check` | Lists where code breaks the style, or a lesson from a bug that [`bug-proof`](../bug-proof/) added to `AGENTS.md`. Edits nothing |
| `fix` | Plans the changes, waits for your yes, and applies them with tests before and after |

Without paths, `check` and `fix` take your uncommitted changes, else the current branch, else the last commit.

Examples:

```
/code-style
/code-style check
/code-style fix src/billing/
```

## The style

Twenty-two rules, each with a reason, a test for what breaks it, and when it doesn't apply. In short:

- **Functions:** one word per concept, one job at one level, a flat main path, and a split only when it gains a name worth having.
- **Simplicity:** build for today's need, no interface with a single implementation, extract on the third copy, reuse before writing.
- **Classes:** only for state with rules or real variants. An object is always valid, behavior lives with its data, and sharing code is done by composing, not inheriting. The outside world stays at the edge.
- **Errors and comments:** handle an error where you can act on it, and write comments that say why.
- **Tests:** one behavior per test, named for it. Test what a caller can see, with the input and the expected value in view. Fake only the outside world. Every test runs alone.

Where test files go and how they are named is your project's decision. Setup records what the project does, or the usual place for the language when there are no tests yet. The rules are about how a test is written. They never ask for a test that isn't there.

When two rules pull apart, the project's own decisions come first, then what reads most easily, then fewer parts, then less repetition.

The reasons are the same in every language, and the wording isn't. Setup writes the rules for the language it finds, and asks only when the project is too empty to tell.

## How setup works

1. **See what is there:** the agent files, written rules, linter settings and language.
2. **Learn the style it has** from 8 to 12 established source files and 3 to 5 test files. What the project does one clear way is recorded, even where a rule would say otherwise.
3. **Propose.** You see the choices it made where the code was mixed, the whole section, and which files change.
4. **Write,** after your yes.
5. **Report.**

## Which agents read it

| Agent | How |
|---|---|
| Claude Code | `CLAUDE.md` gets one line, `@AGENTS.md`, which imports it |
| Codex, Cursor and others that read `AGENTS.md` | Directly. [agents.md](https://agents.md/) lists them |
| Gemini CLI | After adding `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}` to its `settings.json`. The skill tells you, and doesn't change it |

An agent needs only `AGENTS.md` to follow the style. To run the skill itself from Codex or Gemini CLI, link this folder into `~/.agents/skills/`.

## What you get

- A marked section of at most 80 lines in `AGENTS.md`, and the import line in `CLAUDE.md`. Either file is created if it isn't there.
- From `check`, a list of findings, each with its line, the rule, why it matters there and the better version. If `AGENTS.md` has a "Lessons from bugs" section from [`bug-proof`](../bug-proof/), the code is checked against those rules too, and a finding there says that the bug may be back.
- From `fix`, uncommitted changes, test results before and after, and copies of the files as they were, kept outside the project.

## Safety

- Commits nothing and installs nothing.
- Writes only its own section and the import line. The rest of `AGENTS.md` and `CLAUDE.md` stays as it was, and nothing is written before your yes.
- Setup doesn't change existing code.
- Running it again keeps your edits to the section and proposes each change on its own. A section written before the tests rules existed gets them proposed as one change.
- Setup doesn't move or rename test files. In `fix`, moving a test file needs its own yes, a fix inside a test keeps every check it had, and the number of tests that ran is compared before and after.
- A fix that others could notice, such as a public name or an error, needs its own yes. Without tests, so does any change to structure.
- A fix that breaks a test is put back.
- Bugs it notices are reported, not fixed.
- It reads the lessons section and never edits it. A test added for a lesson that fails on your code is reported as a bug found, and the code is left alone.

## Files

| File | What it is |
|---|---|
| `SKILL.md` | The modes, and the setup steps |
| `references/rules.md` | The 22 rules, and what changes by language |
| `references/section.md` | The `AGENTS.md` template, where it goes, and how it is updated |
| `references/checking.md` | How check and fix work |

## Related skills

- [`bug-proof`](../bug-proof/) - proves bugs by running them, and adds a rule per kind of bug to `AGENTS.md`. `check` reads those rules.
- [`conventions`](../conventions/) - records in detail how the codebase is written. When its document exists, setup follows it and points to it.
- [`deslop`](../deslop/) - removes what generated code leaves behind.
- [`hotspots`](../hotspots/) - finds the old code worth refactoring, from the history.
- [`test-strength`](../test-strength/) - shows whether the tests would catch a bug, and writes the ones that are missing. This skill only says how a test is written.
