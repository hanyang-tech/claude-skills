# Check and fix

Part 1 is what to compare with what. Part 2 is finding and verifying. Part 3 is the check report, where check mode ends. Parts 4 to 6 are fix mode: the plan, applying it, and the report.

## Part 1 — The target and the yardstick

**The target.** The paths the user gave, read whole. With none: the uncommitted changes, new files included; else the current branch against where it left the default branch; else the last commit. For a change, only the changed lines are in scope. Read the rest of each file to understand them, and don't report on it.

Leave out generated and vendored code.

**The yardstick** is the section between the `code-style` markers in `AGENTS.md`, "Decided for this project" first. `rules.md` explains the reason behind a line and its exceptions. It adds no rules to a section that is there: if the project left a rule out, it doesn't apply.

**No section yet?** Say so, judge by `rules.md` together with how the surrounding code is written, and offer `/code-style` setup at the end. Don't write the section on the way.

## Part 2 — Finding and verifying

Go through the section rule by rule for every file in scope. Then try to disprove each finding before keeping it:

- **Is it really broken?** Name the line of the section it breaks, and show that its test is met. "Could be nicer" is dropped.
- **Is there an exception?** The "Not when" in `rules.md`, a framework that asks for it, or a comment that gives the reason.
- **Does the project do this everywhere?** Then it is the project's style and not a finding. If the section says otherwise, the section is what's wrong: report that once, as a line to update.
- **Is the count right?** For "one implementation", "no current use", "one caller" or "third copy", search the whole project, tests and configuration included.
- **Is the better version better?** Write it out. If it has more parts or reads worse where it is used, drop the finding.

Bugs noticed on the way are not style findings. List them apart, and leave them unfixed.

## Part 3 — The check report

Check mode edits nothing and runs no tests. Report, the most costly to live with first:

```
Checked <target> against the style section in AGENTS.md.

<n>. <path:line> — <the rule, in the section's words>
   Why it matters here: <what goes wrong, or what the reader has to work out>
   Better: <the code as it would be, or the change in a sentence when it is larger>
```

- One finding for each line of the section that is broken. The same thing in several places is one finding with all its places.
- Nothing found: say so in a line. Don't look for something to fill the report with.
- At the end, only those that apply: bugs noticed, lines of the section to update, and parts of the target that weren't checked.

If there were findings, offer to fix them.

## Part 4 — The fix plan

Do Parts 1 and 2 first, or start from a check report made in this session if the files haven't changed since.

**Find the tests.** Work out the command that covers the target, and run it before any edit. Its result is the baseline. A test that fails now isn't held against a fix later. Run only the project's own commands, with what is installed.

**Give each fix a kind:**

| Kind | What it is | Needs |
|---|---|---|
| **Same behavior** | Names, order, shape: inlining, early returns, moving a rule into the class that owns the data, with every caller updated | A yes to the plan |
| **Visible change** | Anything a caller, a user or stored data could notice: a public name or signature, the type or text of an error, a side effect or its order, an error that now rises | Its own yes |

**Pick the version others notice least.** Keep the text of messages, the order of side effects and the public names as they are, unless the style line being fixed needs them to change. A fix that can be done without a visible change is done that way.

When unsure, it is a visible change. A name is public when something outside the project may use it, such as a library's exports, an API or a command line.

**When no tests can run,** or none reach the code a fix touches, say so in the plan. A same-behavior fix that changes structure then needs its own yes too. Offer to write tests for the current behavior first. A local rename or a comment doesn't need one.

**Show the plan and wait:** the fixes in order, each with its finding, its kind and what changes; what the tests cover; the visible changes one by one; the findings you suggest leaving, and why. A yes to the plan covers the same-behavior fixes only.

## Part 5 — Applying

Work in the user's files, one batch at a time. A batch is one fix, or a few that only make sense together. Several small renames or comments in one file can share a batch.

For each batch:

1. Copy every file it touches to a folder outside the project. Keep the first copy of each file as well, as it was before any fix.
2. Make the change and nothing else. Don't reformat or improve the lines around it. Update every caller. Remove imports the change left unused.
3. Run the formatter if the project has one, then the linter or type checker, then the tests.
4. If a test that passed before fails, put the batch's files back from its copies, and delete any file it added. Record why. Don't change the test to make it pass, and don't debug the fix into place.

A test that breaks only because it reached into something that moved, such as setting a field that now has a method, has to change with the code. Say so in the plan, and change how it reaches the code, never what it expects. What a test expects changes only where a visible change the user approved says so, and the plan names that test. If either wasn't in the plan, put the batch back and ask.

Tests the user asked for first are a batch of their own, before any fix. They must pass on the code as it is.

At the end, run the whole test suite once, and read the whole difference against the first copies. It must hold only planned changes, and it must follow the style section itself.

## Part 6 — The fix report

- What changed, fix by fix, with the files.
- Tests before and after, with the command. If some code had no tests, say which.
- What was put back or left alone, and why.
- Bugs noticed and not fixed.
- Where the copies are, and that nothing is committed.
