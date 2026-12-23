# Check and fix

Part 1 is what to compare with what. Part 2 is finding and verifying. Part 3 is the check report, where check mode ends. Parts 4 to 6 are fix mode: the plan, applying it, and the report.

## Part 1 — The target and the yardstick

**The target.** The paths the user gave, read whole. With none: the uncommitted changes, new files included; else the current branch against where it left the default branch; else the last commit. For a change, only the changed lines are in scope, the removed ones included: a filter or a test case that the change took out is part of it. Read the rest of each file to understand them, and don't report on it.

Leave out generated and vendored code.

**The yardstick** is the section between the `code-style` markers in `AGENTS.md`, "Decided for this project" first. `rules.md` explains the reason behind a line and its exceptions. It adds no rules to a section that is there: if the project left a rule out, it doesn't apply.

**Lessons from bugs.** If `AGENTS.md` also has a section between `bug-proof` markers, each rule in it is part of the yardstick. `/bug-proof` wrote those lines after a bug, and the "Why:" on each line is its reason. `rules.md` has no entry for them. With no such section, nothing changes.

**A section with no Tests group** says nothing about how tests are written, so rules 18 to 22 are not applied. Say in the report that the tests were judged by the other rules only, and offer `/code-style` to add the group. If the section has a line saying the project wants no rules for tests, say nothing about it and offer nothing.

**No section yet?** Say so, judge by `rules.md` together with how the surrounding code is written, and offer `/code-style` setup at the end. Don't write the section on the way. Lessons from bugs still apply when only they are there.

## Part 2 — Finding and verifying

Go through the yardstick rule by rule for every file in scope: the style section, then the lessons. Then try to disprove each finding before keeping it:

- **Is it really broken?** Name the line of the style section or the lesson it breaks, and show that its test is met. "Could be nicer" is dropped.
- **Is there an exception?** The "Not when" in `rules.md`, a framework that asks for it, or a comment that gives the reason.
- **Does the project do this everywhere?** Then it is the project's style and not a finding. If the section says otherwise, the section is what's wrong: report that once, as a line to update.
- **Is the count right?** For "one implementation", "no current use", "one caller" or "third copy", search the whole project, tests and configuration included.
- **Is the better version better?** Write it out. If it has more parts or reads worse where it is used, drop the finding.
- **Is it about how a test is written?** A rule about tests is broken only by a test that is there. Code with no test is never a finding under those rules. A lesson from a bug can still ask for one.

**For a lesson from a bug,** four things differ:

- **Older code that breaks it is not the project's style.** The lesson exists because that way went wrong. Don't drop the finding, and don't propose changing the lesson.
- **A lesson that asks for a test is checked by reading the tests.** Search them for a test of the case the lesson names. Finding runs no tests.
- **What the lesson asks for is never dropped as "more parts".** A filter, a check or a test that a lesson names is the better version, even when it adds lines.
- **Breaking a lesson can mean the bug is back.** That the lesson is broken is certain from reading. That the bug is back is not, since nothing was run. Say in the finding that the bug may be back, and offer `/bug-proof` on the change to prove it.

Bugs noticed on the way are not style findings. List them apart, and leave them unfixed. A bug that is already a finding against a lesson isn't listed a second time.

## Part 3 — The check report

Check mode edits nothing and runs no tests. Report, the most costly to live with first:

```
Checked <target> against the style section and the lessons from bugs in AGENTS.md.

<n>. <path:line> — <the rule, in the section's words> (style | lesson)
   Why it matters here: <what goes wrong, or what the reader has to work out>
   Better: <the code as it would be, or the change in a sentence when it is larger>
```

- One finding for each line of a section that is broken. The same thing in several places is one finding with all its places.
- The first line names what was read: both sections, or the one that is there. With lessons and no style section: "against the lessons from bugs in AGENTS.md, and against the default rules, since the project has no style section".
- A finding against a lesson says that the bug it came from may be back.
- Nothing found: say so in a line. Don't look for something to fill the report with.
- At the end, only those that apply: bugs noticed, lines of the section to update, and parts of the target that weren't checked.

If there were findings, offer to fix them. If any is against a lesson, offer `/bug-proof` on the change as well.

## Part 4 — The fix plan

Do Parts 1 and 2 first, or start from a check report made in this session if the files haven't changed since.

**Find the tests.** Work out the command that covers the target, and run it before any edit. Its result is the baseline. If a test file in the target isn't reached by the project's command, say so at the top of the plan, and run that file by itself for its baseline where the runner can. A test that fails now isn't held against a fix later. Run only the project's own commands, with what is installed.

**Give each fix a kind:**

| Kind | What it is | Needs |
|---|---|---|
| **Same behavior** | Names, order, shape: inlining, early returns, moving a rule into the class that owns the data, with every caller updated | A yes to the plan |
| **Visible change** | Anything a caller, a user or stored data could notice: a public name or signature, the type or text of an error, a side effect or its order, an error that now rises | Its own yes |

**Pick the version others notice least.** Keep the text of messages, the order of side effects and the public names as they are, unless the style line being fixed needs them to change. A fix that can be done without a visible change is done that way.

When unsure, it is a visible change. A name is public when something outside the project may use it, such as a library's exports, an API or a command line.

**A finding against a lesson** can need more than one of three fixes, each listed on its own in the plan:

- **A change that keeps behavior,** such as a docstring: a same-behavior fix.
- **A test the lesson asks for:** covered by a yes to the plan, and added as Part 5 describes. Where nothing written says what the code should do, such as where counting starts, the test records what it does now. Say so in the plan, since that may be the bug.
- **A fix that changes what the code returns or does,** such as putting a lost filter back: a visible change that needs its own yes, since it mends a bug that nobody has proven yet. Say that `/bug-proof` can prove it first.

**A fix inside a test file** is a same-behavior fix only when the tests check the same thing after it: the same calls to the code under test, the same inputs, the same expected values. These qualify:

- **Renaming a test.**
- **Splitting one test into two.** A check that followed both behaviors goes into both halves.
- **Moving setup** into view or into a helper.
- **Writing out an expected value that was computed,** when the value written is what the expression gives today. Evaluate the expression once to get the value, which is the one command outside the project's own that this needs. The plan shows each value, and says that it records what the code returns now, which nobody has checked against what it should return, and that the test no longer follows the constant or function it was computed from.

A rename or a split can change the order tests run in. Where a test depends on that order, which is itself a finding, keep the order or say in the plan that it will fail.

These need their own yes:

- **Moving or renaming a test file,** or merging it into another one. The runner may stop finding it, and other people's branches touch it. For a file the runner doesn't find today, the move is what makes its tests run, so they may fail: say so. Name any empty folder or init file the move leaves behind, and remove it in the same batch.
- **Replacing a fake with the project's real code.** The test may now fail on a bug the fake was hiding. Where the real code needs a different input to reach the same expected value, change the input, never the expected value, and name it.
- **Anything that removes a check or a whole test, or changes what one compares.** Say what is lost. For a check on private state, the plan says which it proposes: the nearest check a caller could make, or none.

**When no tests can run,** or none reach the code a fix touches, say so in the plan. A same-behavior fix that changes structure then needs its own yes too. Offer to write tests for the current behavior first. A local rename or a comment doesn't need one.

**Show the plan and wait:** the fixes in order, each with its finding, its kind and what changes; what the tests cover; the visible changes and the test changes that need their own yes, one by one; the findings you suggest leaving, and why. A yes to the plan covers the same-behavior fixes only.

## Part 5 — Applying

Work in the user's files, one batch at a time. A batch is one fix, or a few that only make sense together. Several small renames or comments in one file can share a batch.

For each batch:

1. Copy every file it touches to a folder outside the project. Keep the first copy of each file as well, as it was before any fix.
2. Make the change and nothing else. Don't reformat or improve the lines around it. Update every caller. Remove imports the change left unused.
3. Run the formatter if the project has one, then the linter or type checker, then the tests.
4. If a test that passed before fails, put the batch's files back from its copies, and delete any file it added. Record why. Don't change the test to make it pass, and don't debug the fix into place.

A test that breaks only because it reached into something that moved, such as setting a field that now has a method, has to change with the code. Say so in the plan, and change how it reaches the code, never what it expects. What a test expects changes only where a visible change the user approved says so, and the plan names that test. If either wasn't in the plan, put the batch back and ask.

Tests the user asked for first are a batch of their own, before any fix. They must pass on the code as it is.

A test that a lesson asks for is a batch of its own too, whether it is a new test or a case put back into an existing one. If it fails on the code as it is, that is a bug found: put the test files back as they were, keep the test file with the failing test and its output beside the copies, and leave the code alone. From then on the bug is shown by a run, so the report says it is back and gives the failure. The fix is still a visible change and waits for its own yes. On that yes, the fix and the kept test go in together. `/bug-proof` adds what one failing test doesn't show: whether the change brought the bug in, and its cause.

**After a batch that touched a test file,** compare what ran with the baseline. The runner's count of tests is the same, or differs exactly as the plan said (a test split in two adds one). List the test names before and after where the runner can print them. Count the checks in each changed test, across both halves where one was split: none is gone, apart from those the plan named and the user approved. A test file the runner no longer finds still ends in "OK", so a count lower than the plan said means the batch goes back.

At the end, run the whole test suite once, and read the whole difference against the first copies. It must hold only planned changes, and it must follow the style section and the lessons itself, apart from the findings still waiting for a yes, which the report lists.

## Part 6 — The fix report

- What changed, fix by fix, with the files.
- Tests before and after, with the command and the number of tests each time. If some code had no tests, say which.
- What was put back or left alone, and why.
- Bugs noticed and not fixed.
- Where the copies are, and that nothing is committed.
