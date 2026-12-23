# Proof

What counts as a bug, how to find and screen candidates, what a reproduction has to be, and how a cause is tested.

## Part 1 — What counts as a bug

A bug is listed when all of these hold:

1. A reproduction ran on the change and failed.
2. It failed on the line that shows the wrong behaviour, not on its own setup.
3. The expected result has a source (the table below).
4. A real caller can reach it: the input is valid by the code's own checks.
5. A trial change at the cause made the reproduction pass, with the covering tests still passing.

**Where the expected result may come from**

| Kind | The evidence | Counts when |
|---|---|---|
| **Broken test** | A test the project already has passes on the base and fails on the head | Nothing written says the behaviour was meant to change |
| **Regression** | The reproduction passes on the base and fails on the head | The same |
| **Crash** | An unhandled exception, a hang, a corrupted record or lost data on valid input | The code doesn't document that failure as its answer to that input |
| **Broken contract** | The code does something else than a written source says | The source is quoted with its location: a spec, docstring, type, README, ticket, the PR description, or the user's answer |

**Not a bug**

- **Behaviour the change meant to alter.** If the commit message or the PR says "refunds now exclude shipped lines", an old test that expects the old answer is a stale test. List it under Questions as "test needs updating", not as a bug.
- **A difference nobody can observe:** log wording, timing, the order of an unordered result.
- **Wrong only by taste:** style, naming, structure, missing tests. Code that breaks one of the project's style rules is not a bug either. That is for `/code-style check`.
- **Expected by your own judgement alone.** With no source, write a question: "what should `discount()` return for an unknown code?"

**Where the bug came from.** The base run decides it, and the report says which:

- **Passes on the base:** the change brought it in.
- **Fails the same way on the base:** it was already there. Still a bug, listed in its own section.
- **The code isn't in the base:** it is in code the change adds, and only a written source can say what is expected.
- **Fails some other way on the base:** unclear. Read the output and say what it shows.

## Part 2 — Finding candidates

Read the changed lines and the unchanged code they touch: the callers, the callees, and the tests. Look through each angle.

**A. Logic and data**

- Walk the main case from the written intent with concrete values. Does the result match?
- Conditions: inverted checks, `and` for `or`, `<` for `<=`, an early return that skips needed work.
- Off-by-one: loop bounds, slices, pages, inclusive and exclusive ranges.
- The wrong variable: a copy-paste slip, a shadowed name, a stale value reused.
- Types and units: integer division, rounding of money, seconds for milliseconds, naive and aware times.
- A default that hides a real value: `x or default` when `x` can be `0`, `""` or `False`.
- State: a field updated in one place and not the other, a cache not cleared, an update that isn't atomic.

**B. Inputs and edges**

- Empty, missing and null: an empty list, an absent key, an optional field left out.
- Boundaries: 0, 1, -1, the largest value, exactly at the limit, a single element.
- Duplicates, unsorted input where sorted is assumed, Unicode, whitespace, case.
- Time: the end of a month, a leap day, a change of time zone or clock.
- The first run with no earlier data, and data written by the version before.

**C. Failure and concurrency**

- Each call that can fail (network, database, file, subprocess): what happens when it errors, times out or returns half a result?
- Errors swallowed, or turned into an empty result the caller can't tell from "nothing found".
- Work left half done: two writes with no transaction, a file left open, a lock not released.
- A retry that repeats something that must happen once.
- Two requests at once: check-then-act, a shared value changed without a lock.

**D. Contracts, callers and safety**

- Every caller of a changed function: does each still pass what it expects and handle what it returns?
- A changed signature, return shape, error type, default, or stored format, and code written against the old one.
- Input from outside that reaches a query, a path, a command or a template unchecked.
- A check for who may do something, removed or skipped on one path.
- Secrets or personal data in logs or error messages.

**Angle groups.** Lean reads all four at once. Standard reads A with B, then C with D. Thorough with two finders gives one A and B, the other C and D. With four, one each.

**A candidate has to be testable.** Each one states:

- **Where:** `file:line`.
- **Trigger:** the input or state, in concrete values.
- **Happens:** what the code does with it.
- **Should:** what it should do, and the source that says so.
- **Kind:** from the Part 1 table.

A suspicion with no concrete trigger is not a candidate yet. Find the trigger by reading, or leave it out. Report at most eight per angle group, the most likely first.

## Part 3 — Screening

Screening costs a read. Proving costs a reproduction and several runs. So drop early what reading can settle, and only that.

1. **Merge.** Two candidates with one root cause are one candidate. Keep the clearer trigger.
2. **Try to make it impossible.** Follow the trigger back from the failing line to an entry point:
   - Is the value checked or normalised on the way in?
   - Does any caller pass it? A private helper that no code path reaches with that input isn't failing for anyone. A public function or method counts as an entry point even when nothing in the repository calls it.
   - Does the framework, the type system or a database constraint rule it out?
   - Does an existing test cover exactly this case and pass on the head?
3. **Give each a status:**

| Status | Meaning | Needs |
|---|---|---|
| `prove` | Goes to Step 5 | A rank |
| `merged into <id>` | The same root cause | The other id |
| `disproved` | Reading shows it can't happen | The `file:line` that rules it out |
| `cannot run` | Real as far as reading goes, but no reproduction is possible here | Why, and what would prove it |
| `question` | Nothing written says what should happen | The question for the user |
| `not attempted` | Over the cap | Its rank |

4. **Rank** what is left:
   - First by origin. The change is what the user asked about, so a bug it may have brought in ranks above one that looks older.
   - Then by what goes wrong: lost or corrupted data, money, and security before wrong results, before a crash on rare input.
   - Then by how likely the trigger is in normal use.

A doubtful candidate goes on to proving. Screening drops only what a cited line rules out, because a real bug dropped here is never seen again. Everything dropped is listed in the report with its reason.

## Part 4 — Reproductions

**Rules**

- **Enter where a real caller enters:** the public function or method, the handler, the command. Calling a method on an object that an entry point returns is what a real caller does. Calling a private helper with a value no caller could pass is not.
- **Use valid input.** If the code validates its input, the reproduction's input passes that validation.
- **Don't fake the code under test.** Fakes are for the outside world only: the network, the clock, a paid service. A fake behaves as the real thing is documented to.
- **Assert the behaviour.** The failure is the assertion or the error that shows the bug. An import error, a missing fixture or a syntax error is a broken reproduction.
- **Name the failure exactly.** `expect` in `proof.json` is the text of that assertion or error, such as `AssertionError: 100 != 40`. A word like `Error` or `FAILED` matches anything and is refused.
- **Make it small and repeatable:** one behaviour, no sleeps, no dependence on the time of day or on test order. The script runs it twice and a flaky one is not a proof.
- **Write it like the project's tests,** with the same runner and layout and by the style rules in the brief, so it can become a regression test as it is.
- **Exit non-zero when the bug is there.** A script that prints the wrong value and exits 0 proves nothing to the rerun.

**Ways a reproduction lies, and the check for each**

| The lie | Check |
|---|---|
| It fails on setup | Read the failing output. The last frame is in the code under test or in the assertion. |
| It gets there past validation | Trace the input from the entry point. Every check on the way accepts it. |
| It fakes the unit under test | Nothing in the path from entry point to failing line is replaced. |
| The expected value is made up | Open the source and find the sentence. |
| It runs other code than the copy | The trial change flips the result. If editing the copy changes nothing, the test runs something else. |
| It passes for the wrong reason after the trial change | The trial change is at the cause. It doesn't special-case the test's input or catch the error. |

**Making a copy runnable.** The copies hold what git tracks, and untracked files for an uncommitted target. What git ignores has to be pointed at, never installed:

| Ecosystem | How |
|---|---|
| Python | Use the repository's interpreter directly (`<repo>/.venv/bin/python`), not `uv run` or `poetry run`, which may install. Set `PYTHONPATH` to the copy's source directory in the proof's `env`, as `{tree}/src`, so an editable install doesn't point back at the user's repository. |
| JS / TS | `--link node_modules`, and the same for each workspace's `node_modules`. |
| Go | Nothing. Pass `-count=1` so cached passes aren't reused. |
| Rust | `CARGO_TARGET_DIR={tree}/../target` and `--offline`. |
| Java | `mvn -o` or `gradle --offline`. |
| Ruby | `bundle exec` from the copy, and `--link vendor/bundle` when gems are vendored. |

Run only the tests that are needed: the reproduction, and for `check_cmd` the tests covering the changed files. Never the full suite, unless it takes seconds.

**What can't be run here**

| The suspicion | Why | What would prove it |
|---|---|---|
| A race between two requests | The interleaving can't be forced from outside | A hook or barrier that holds one request at the gap |
| Behaviour of a live service | No network and no credentials | The service's documented response, replayed as a recorded fixture |
| A failure at scale | Size or time | A benchmark at realistic size (`/perf-pass`) |
| Anything in a project that can't run its tests | Nothing runs | A working test command |
| Something that needs an install or a secret | Not available by rule | The user running the steps |

Each goes in the report as not proven, with the trigger, the reading that supports it, and the last column.

**A race can be run when the order can be forced from outside the code under test** and the reproduction then fails on every run: a hook the code already has, or a collaborator the code takes as an argument and the test controls. Tracing into the code, patching its internals or sleeping and hoping is not forcing it. Such a reproduction shows only that some order of steps is possible, and it goes under not proven.

## Part 5 — Cause, fix location, and prevention

**The cause is the wrong assumption,** stated in a sentence: "`refundable` assumes `_sum` filters shipped lines, and it doesn't." Where the code fails and where it is wrong are often different places. `fails_at` is where the wrong value shows. The fix location is where the assumption is made.

**Test it with a trial change.** In the copy, make the smallest change that corrects the assumption.

- The reproduction passes, and the covering tests pass: the cause is shown. Save the change as `trial.patch`. The lines it touches are "Fix here".
- The reproduction still fails: the cause is wrong. Look again. Two attempts, then record it as reproduced with the cause not shown.
- The reproduction passes but covering tests break: the place may be right and the change isn't. Try once more. If that also breaks tests, record it as reproduced with a trial change that breaks tests, and name them.

A trial change must not edit the reproduction, special-case its input, or catch and hide the error. It is a suggestion for the user and is never applied to their code.

**Write the trial change in the project's style,** by the rules named in the brief, so the user can take it as it is. It stays the smallest change that corrects the assumption. If the code around it breaks a style rule, leave that code alone.

**The path** runs from an entry point a user or caller touches to the function that holds the failing line, each hop as `file:line name`, where the line is the one the function is defined on. Helpers that function calls are not part of it. Read each hop. Don't infer one. A hop is a call the code makes. When the caller gets an object from one entry point and then calls a method on it, write both as the caller's steps: `shop/api.py:6 create_order (returns the Order)`, then `shop/order.py:26 Order.tax (called on it)`.

**How it got through.** Say what let the bug reach the change, from what can be checked:

- **No test for the case.** Name the test file and what its cases cover.
- **One rule in two places,** with only one updated. Name both.
- **A contract that is written nowhere:** the caller and the callee each assume something different. Name both ends.
- **A type that allows the bad value:** an optional that is never checked, a string where a set of values is meant.
- **A refactor that changed behaviour** while described as not changing it. Quote the commit message.

Why the author wrote it is a reading of the evidence. Begin that part with "Likely:".

**Prevention** has two parts, and both are required:

- **The test:** the reproduction, as a regression test. It fails now and passes with the trial change, and the script has shown both. Name where it belongs in the suite by the project's own layout, such as the module's existing test file, and the name it would take there.
- **The guard** against this kind of bug, the strongest that fits:
  1. **Make it impossible:** a type, one place for the rule, a constraint in the database.
  2. **Make it caught:** a test at the boundary, a lint rule, an assertion.
  3. **Make it written:** a rule in the project's `AGENTS.md` or conventions doc. Part 7 says how to word one. Look at the STYLE RULES in the brief first. If the rule is already there, the guard is to check the change against it, named with the rule's location. For a rule in the style section or the lessons section of `AGENTS.md`, `/code-style check` does that.

  If the regression test is all that is needed, say "none needed beyond the test" and why.

**The same mistake elsewhere** (standard and thorough; lean skips this). Search the codebase for the pattern that caused the bug: the same helper called the same way, the same check missing, the copy of the rule. Each hit goes in `siblings` with its location and is a candidate, not a bug. It is listed as "same mistake, not proven" unless it gets its own proof. Write what was searched for in the proofs table (`4-proofs.md`, or a prover's own `4-proofs-<group>.md`), also when nothing was found.

**Shared causes.** When two or more proven bugs come from one cause, such as one helper or one missing check, say so once at the top of the report. That cause is the one to fix first.

## Part 6 — Judging

**What the script decides,** and nobody argues with:

| Result | Meaning |
|---|---|
| head `fails` | Every run on the head exited non-zero with the `expect` text |
| head `passes`, `other failure`, `flaky`, `timeout` | Not reproduced |
| base `passes` / `same failure` / `absent` / `other failure` | Where the bug came from (Part 1) |
| trial change `fixes` | The reproduction passes with `trial.patch` applied |
| covering tests `pass` | `check_cmd` passes with the trial change |

**What the judge decides,** for every proof the script calls `PROVEN`. The judge's job is to refute. It reads `proof.json`, the reproduction, `trial.patch` and the saved outputs, opens the code, and may run things in a copy of its own.

1. **Right failure:** does `out-head-1.txt` show the wrong behaviour the title claims, such as the wrong value in the reproduction's assertion or an error raised at `fails_at`? Or a setup error that happens to contain the `expect` text?
2. **Reachable:** follow the reproduction's input from its entry point. Is that a real entry point (a public function, method, handler or command, also when nothing in the repository calls it), and does every check on the way accept the input? An object built around its own constructor's checks is not reachable.
3. **Nothing faked:** is any code on the path replaced by a fake?
4. **Expected is written:** open `source`. Does it say what `expected` claims? For a regression, does anything written say the behaviour was meant to change?
5. **Cause, not symptom:** does `trial.patch` correct the assumption in `cause`, or does it special-case the input, swallow the error, or weaken a check?
6. **Path:** does each hop in `path` call the next, or, for a method called on a returned object, is it the caller's next step as Part 5 describes?
7. **Origin:** does the base run's output support the `origin` in `result.json`?

**Verdicts**

- `UPHELD`: every check holds.
- `REJECTED`: a check fails. Name the check and give the evidence: a `file:line`, an output line, or a command and its result.
- `NOT A BUG`: the behaviour is intended or can't be observed. Cite what says so.

The seven checks decide the verdict. A mistake in another field, such as an `impact` that overstates or a `got_through` that names the wrong test, doesn't reject a proof: give `UPHELD` with a note naming the field and what is wrong, and the field is corrected before the report. A trial change that breaks one of the project's style rules gets a note too.

A rejection is evidence, not an opinion. "The input looks unrealistic" is not enough; "`api/orders.py:40` rejects a negative quantity before this line is reached" is. A rejected proof may be repaired once and rerun. If it isn't upheld then, it moves out of the bug list with the judge's reason.

At lean there is no second agent. Go through the seven checks yourself, write the answers in `5-verify.md`, and say in the report that the proofs were judged by the agent that wrote them.

## Part 7 — Rules for the next writer

A regression test stops one bug coming back. A rule in `AGENTS.md` is read by every agent before it writes code, so it can stop the kind. This part says which rules to propose and how to word them.

**Which bugs get a rule**

- **One rule per kind of bug, not per bug.** Bugs with a shared cause give one rule. Bugs that were already there count as well.
- **Only where a writer who followed the rule would not have written the bug, or would have caught it before finishing,** and where the rule applies beyond the one function. A one-off slip that no rule would have caught gets its regression test and nothing more: say "no rule: <why>".
- **At most five per run.** A long list of rules is followed less closely than a short one.

**How to word one**

- **One line that says what to do,** in the words the project's own style rules use, as a plain bullet.
- **Name the situation,** so the writer knows when it applies: "When code moves into a shared helper, …".
- **General enough for the kind, specific enough to act on.** "Be careful with refunds" and "write more tests" are neither.
- **End with the reason in a few words,** saying what went wrong: "Why: a refund included shipped lines." Don't cite bug ids or the work directory, which won't mean anything later.

| Bug | Rule |
|---|---|
| A filter was lost when a sum moved into a shared helper | When code moves into a shared helper, each caller keeps its own filter, and each caller has a test with input the filter removes. Why: a refund included shipped lines. |
| A function raised on a value its docstring said it accepts | A lookup that the docstring gives a fallback for uses that fallback in the code, with a test for a missing key. Why: an unknown discount code crashed a quote. |
| A page function skipped the first page | A function that takes a page or index says in its docstring where counting starts, and has a test for the first and the second page. Why: page 1 showed page 2. |

**A rule that is already there.** Read the project's rules before proposing. A rule covers the bug when a writer who followed it would not have written this bug. A rule about how to write something doesn't cover a bug about something that is missing. If one already covers the bug, don't add another. Report "already a rule: `AGENTS.md:<line>`, and the change didn't follow it". A second copy of a rule doesn't make it followed. When the rule is in the style section or the lessons section of `AGENTS.md`, suggest `/code-style check` on the change, which reads both. For a rule kept anywhere else, such as `CLAUDE.md` or a conventions doc, say that nothing checks it automatically.

**What a rule can't do.** It guides whoever reads it. It doesn't check anything. Where the guard under Prevent can be a type, a constraint or a test, that guard is stronger, and the rule comes on top of it.
