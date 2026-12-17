# The style section

Part 1 is the template. Part 2 is how to word it. Part 3 is where it goes. Part 4 is updating one that is already there. Part 5 is the checks.

## Part 1 — The template

The section sits between two markers, which is how a later run finds it.

````markdown
<!-- code-style:start -->
## Coding style

Follow this for all new and changed code. Leave code the task doesn't touch as it is.

**Decided for this project**
- <language and version; how code is laid out, in a line>
- <errors: the one way this project does it, with a path that shows it>
- <classes and functions: which one this project uses for what, with a path>
- <naming, outside access, or anything else the project settled or had mixed>
- <formatter and linter commands: the project's, else the language's standard formatter if it has one. "Formatting is `<command>`'s job.">

**When rules conflict:** what is decided above, then what reads most easily where the code is used, then fewer parts, then less repetition.

**Functions**
- <rules 1 to 6, as they read in this language>

**Simplicity**
- <rules 7 to 10>

**Classes** <or the language's own word: "Types and methods" in Go>
- <rules 11 to 15>

**Errors and comments**
- <rules 16 and 17>
<!-- code-style:end -->
````

## Part 2 — Wording it

**At most 80 lines, markers included.** Every agent loads it in every session, and a long file is followed less closely. Most projects need 40 to 60.

**One rule, one line or two.** Say what to do, then the test for it. Add a short piece of code only where the words alone could be read two ways. Use the project's own names in it.

**Write for the project's language.** "Dataclass", not "record". In Go, don't mention inheritance. Drop a rule that can't come up.

**Keep the meaning of all 17 rules.** Two that say nearly the same thing in this project can share a line. A rule the project's own style replaces is left out, and the project's version goes under "Decided for this project".

**It has to make sense alone.** Its readers don't have this skill. No rule numbers, no "see rules.md", no mention of the skill outside the markers.

**A decision is something the project shows.** It comes from a written rule, or from code that does it in at least two places, and it carries a path: "Errors: raise a subclass of `AppError`; `api/errors.py` turns them into responses." A path goes in only if it exists. What one file happens to do once is left to the rules, and nothing is added to a decision that the code doesn't show. The language, the test command and the formatter line need no second place.

**Keep the exception when the rule would be wrong without it.** "No boolean that switches behavior" needs "a boolean that is stored data is fine", or it gets applied to every boolean.

**Two languages in one project** share the section. Under "Decided for this project" each gets its own line, and a rule that differs says so.

**`docs/conventions.md` or `docs/patterns.md`,** when there is one, stays the place for detail. Add a line under "Decided for this project" that points to it, and don't copy it.

## Part 3 — Where it goes

`<root>` is the top of the repository, or the current directory when there is no repository.

**`AGENTS.md`**

| Found | Do |
|---|---|
| None | Create `<root>/AGENTS.md` with the section alone. |
| One without the markers | Add the section at the end, after a blank line. |
| One with the markers | This is an update. Follow Part 4. |
| One that is a link to `CLAUDE.md` | Add the section to the file it points at. `CLAUDE.md` then needs nothing. |
| Style rules already written in `AGENTS.md` by someone | They are the project's decisions. Keep them where they are. The section agrees with them and doesn't repeat them. |

**`CLAUDE.md`**

Claude Code reads `AGENTS.md` when there is no `CLAUDE.md`, and only in recent versions. The import works in all of them.

| Found | Do |
|---|---|
| None | Create `<root>/CLAUDE.md` holding the one line `@AGENTS.md`. |
| `<root>/CLAUDE.md` with no import | Add `@AGENTS.md` as its first line, followed by a blank line. |
| Only `<root>/.claude/CLAUDE.md` | The same, with `@../AGENTS.md`. The path is read from the file's own folder. |
| It has the import already, or is a link to `AGENTS.md` | Nothing. |

**Style rules that are only in `CLAUDE.md`** don't reach the other agents. Put each one in the section as a decision, in a few words, and leave `CLAUDE.md`'s own text as it is.

An import inside backticks or a code block doesn't count, and neither does a sentence such as "see AGENTS.md".

If `AGENTS.md` already had other content, the import makes Claude Code load that too. Say so when showing the proposal.

**Other agents.** If the project has a `GEMINI.md` or a `.gemini` folder, tell the user that Gemini CLI reads `AGENTS.md` only when its `settings.json` says so: `"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}`. Don't change it.

## Part 4 — Updating

The section that is there is the project's decision, whoever wrote each line.

1. Read it as it is, the user's edits included.
2. Compare it with the project today and with the rules. Look for: a path that no longer exists, a decision the code has clearly moved away from, a rule that is missing, a line nobody could check.
3. Propose each change on its own: the line now, the line proposed, and why. A rule the user removed or changed stays that way. Mention it at most once.
4. Change only the lines the user agreed to. If nothing needs changing, say so and write nothing.

## Part 5 — Checks

Before showing it:
- Each rule could be judged the same way by two people who have only the section.
- Nothing in it contradicts a written rule of the project, or itself.
- Every path and command in it exists.
- It is 80 lines or less.

After writing it:
- There is one start marker and one end marker in `AGENTS.md`.
- Everything outside the markers is byte for byte what it was, apart from the blank line before the section. In `CLAUDE.md`, the only difference is the import.
