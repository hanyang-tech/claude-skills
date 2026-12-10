# Build prompts

For a prompt that asks for something to be made: an app, a feature, a service, a tool, a script, an integration. Part 1 says when this topic applies. Part 2 lists what the prompt needs. Part 3 is the four stages and what to ask of each. Part 4 sizes the prompt to the idea. Part 5 is the shape to write. Part 6 has two examples. Part 7 covers a prompt that continues earlier work, Part 8 handing the prompt to a lifecycle skill, and Part 9 the checks. Part 10 is the angles to look at an idea from.

The idea behind this topic: an idea becomes working software through four things that each can be read and checked, namely what it must do, how it is put together, the code, and the proof that it works. A rough prompt usually names only the idea. The improved prompt asks for all four in order, and says where to stop so that a wrong turn is caught before code is built on it.

## Part 1 — When it applies

**Signals:** "build", "make", "create", "add", "implement", "I have an idea for", "an app that", "a tool to", "automate"; something described by what it will do once it exists.

**Not this topic:**
- Fixing a named bug, a rename, a refactor with no new behavior, a one-line change. Four stages would be ceremony. Use `general`.
- A question about how something could be built ("what's the best way to sync two calendars?"). That is `research` until the user wants it built.
- A review of code that exists. Other skills do that.

## Part 2 — What the prompt needs

On top of the seven elements in craft.md Part 1.

| Element | What to pin down | Where to read it | Worth a question when | Otherwise assume |
|---|---|---|---|---|
| **The idea** | What it is, in one sentence, in the user's words | The prompt | It can't be said in one sentence | — |
| **Who and why** | Who uses it, and what problem it removes | The prompt, the conversation, the README | It changes what gets built: a tool for the user alone needs no accounts, one for customers does | The user themself. No reason is invented: `Why` is left out, or is one plain line listed as an assumption |
| **Scenarios** | The two to five things someone does with it, each from start to finish | The prompt | None can be inferred | Derive them from the idea, and list them as assumed. A derived scenario shows what the user asked for in use. It doesn't bring in a capability they didn't name, such as a log, an export or a settings screen |
| **First version** | What is in, and what is left out on purpose | The prompt | The idea is large or open-ended | The smallest version that is useful, with the obvious extras named as left out |
| **Where it lives** | A new project or an existing repository; language, framework, storage; how it is run or deployed | The manifest, the README, `CLAUDE.md` | It is a new project and the choice matters to the user | The repository's own stack. For a new project: the simplest stack that fits, chosen in the design stage and stated there |
| **House rules** | The conventions and patterns files, and the test, lint and build commands | `docs/conventions.md`, `docs/patterns.md`, `CLAUDE.md`, package scripts, the Makefile, CI | Never. Read them, and cite the paths | — |
| **The outside world** | Other systems, APIs and data it reads or writes, and the credentials it needs | The prompt, config files | It touches something real: payments, mail, production data, other people's accounts | Nothing outside. Say so |
| **Quality bar** | A throwaway prototype, an internal tool, or production | The prompt | Usually. It changes the amount of work more than anything else | An internal tool: it works and is tested, and is not hardened |
| **Limits** | Privacy, security, performance, cost, a deadline, whether new dependencies are allowed | The prompt, the house rules | It handles personal data, money or sign-in | No new dependency without saying so. No data leaves the machine |
| **Stopping points** | Where to stop for the user's approval | The prompt | Rarely | After the requirements, and after the design |

Don't ask about anything the runner will decide well in the design stage, such as the name of a table or which library draws the chart. Those belong to the design, which the user sees before any code exists.

## Part 3 — The four stages

The improved prompt asks for the work in four stages. Each one ends in something the user can read. The prompt says what each stage must produce. It doesn't say how to produce it.

**1. Requirements.** What comes out:
- Numbered acceptance criteria, each one observable and something a test could check: "A user who exports an empty list gets a file with only the header row."
- Coverage of every scenario, including what should happen when input is missing, wrong or repeated, and when something outside fails. Only the cases that can happen here.
- The non-goals.
- Every assumption the runner made, marked as one.

**2. System design.** What comes out:
- The parts, and what each one is responsible for.
- The data it keeps, and its shape.
- The interfaces between the parts and to the outside.
- One walk through the main scenario from start to finish, naming each part it passes through.
- The decisions that were real choices, each with the option turned down and why.
- The risks: security, losing data, and the part most likely to be wrong.
- What is reused from the existing code.

Sized to the idea. The design of a script is one paragraph.

**3. Implementation.** What comes out:
- Working code in thin slices. The first slice carries the main scenario end to end, however plainly.
- Each slice has its tests, and names the criteria it covers.
- The house rules are followed.

**4. End-to-end test.** What comes out:
- Each acceptance criterion proven by a test that drives the thing the way a user would: through the screen, the API or the command line.
- Real parts inside, and fakes only at the outside boundary. No test reaches a real payment provider, mail service or production database.
- The failure cases from the requirements.
- A table of criterion, test and result, from tests that were run. Nothing is called passing that wasn't run.

**Stopping points.** By default after stage 1 and after stage 2, because a wrong requirement or a wrong design costs most to fix once code is built on it. For a small build, one stop after the criteria, or none.

**Two sentences every build prompt carries**, in one line for a small build, because they cover what goes wrong most often:
- If a later stage shows that an earlier one was wrong, go back, fix it and say what changed.
- If a criterion can't be met or can't be tested, say so. Don't weaken it quietly.

## Part 4 — Size

| The idea | The prompt |
|---|---|
| A script or a one-screen tool, an afternoon of work | A short prompt. One or two sentences per stage, the criteria as a short list, the design as a paragraph. No stop, or one after the criteria. |
| A feature in an existing codebase | All four stages. The context from the repository matters most: where it plugs in, what to reuse, which rules apply. Stops after requirements and design. |
| A new product or service | All four stages, an explicit first version, and what is left out. Stops after requirements and design. Offer a lifecycle skill (Part 8). |

When unsure which row it is, that is the question to ask: "How big should the first version be?"

## Part 5 — The shape

Sections that would be empty are dropped. The wording inside each section is written for this prompt. The template shows where things go, not what to say.

````markdown
# <What to build, in a few words>

<One or two sentences: what it is and who it is for.>

## Why
<The problem it removes, and what happens today without it.>

## What someone does with it
1. <A scenario from start to finish, in the user's terms>
2. <…>

## First version
In: <what the first version can do>
Left out on purpose: <the obvious extras that wait>

## Where it lives
<A new project, or this repository. The stack and how it runs.>
<Read first: the conventions file, and the code it plugs into, by path.>
<The outside systems it touches, and how tests have to treat them.>

## Quality bar
<Prototype, internal tool or production, and what that means here.>

## Limits
<What must stay as it is and what isn't allowed, each with its reason: data that must not leave the machine, dependencies, a deadline, a budget.>

## How to work
Work in four stages. Each one ends with something I can read.

1. **Requirements.** Start by telling me what you think this idea misses or gets wrong. Then turn the scenarios above into numbered acceptance criteria, each one observable and testable. Cover what should happen when input is missing, wrong or repeated. <Also cover: the cases the angles pass found for this idea, named.> List the non-goals and every assumption you made. Stop and show me before you design anything.
2. **System design.** Give me the parts and what each is responsible for, the data and its shape, the interfaces, one walk through scenario 1 from start to finish, the real decisions with the option you turned down and why, and the risks. <The design has to answer: the risks the angles pass found, named.> Reuse what the codebase already has. Stop and show me before you write code.
3. **Implementation.** Build in thin slices, the first one carrying scenario 1 end to end. Each slice comes with its tests and names the criteria it covers.
4. **End-to-end test.** Prove each acceptance criterion with a test that drives it the way a user would, with real parts inside and fakes only at <the outside boundary>. Include the failure cases.

If a later stage shows that an earlier one was wrong, go back, fix it and tell me what changed. If a criterion can't be met or can't be tested, say so; don't weaken it quietly.

## Done when
- Every acceptance criterion has a test that ran and passed, shown as a table of criterion, test and result.
- I can run it myself with <how>.
- <What the quality bar adds: the lint and type checks pass, the docs say how to run it, …>

## Hand back
<Where the code is, how to run it, the criteria table, and what was left out or couldn't be verified.>

## Assumptions
These were assumed when this prompt was written and I haven't confirmed them. Carry on with them, and repeat them back to me at the first stop.
- <assumption, and what it affects>
````

## Part 6 — Examples

Two illustrations of the size and the kind of additions. The wording and the choices in them belong to these two prompts and shouldn't be reused.

**A small one.** The prompt was: `make a script that renames my photos by date`.

What was missing and worth asking: which date (the one inside the photo, or the file's), and what to do when two photos have the same second. Everything else was assumed.

````markdown
# A script that renames photos by the date they were taken

A command-line script for my own use. It renames every photo in a folder to the date and time it was taken, so the files sort in the order I took them. It only has to work for me: tested, not hardened.

## What it does
1. I run it on a folder. Each JPEG and HEIC file is renamed to `2024-03-09_14-22-07.jpg`, from the date stored inside the photo.
2. When I have two photos from the same second, the later ones get `-2`, `-3` added, so none is written over.
3. When a file has no date inside, it is left alone and I see it listed at the end.

It shows what it would rename and waits for my yes before changing anything, because a wrong rename across a thousand files is slow to undo.

## Where it lives
A single Python file in this folder. Standard library first; if reading the date needs a package, tell me which and why before using it.

## How to work
Tell me first if you think this misses something. Then write the acceptance criteria as a short list, show me, and wait for my yes. Then write the script and its tests. No separate design is needed. If building shows that a criterion was wrong or can't be tested, tell me and fix the criterion; don't change it quietly.

## Done when
- Each criterion has a test that ran and passed. The tests use a temporary folder of small sample files, never my real photos.
- I can run it with `python rename_photos.py <folder>`.

## Assumptions
These were assumed when this prompt was written and I haven't confirmed them. Carry on with them, and repeat them back to me when you show the criteria.
- Only JPEG and HEIC files. Videos and RAW files are left alone.
- Subfolders are not entered.
````

**A feature in an existing codebase.** The prompt was: `add CSV export to the admin users page`.

Nothing was asked. What changed came from reading four files:
- The manifest and the README gave the stack and the test command.
- `docs/conventions.md` existed, so the prompt tells the runner to read it and follow it.
- The admin users page and its existing filter code gave the scenario its detail: "export what the current filter shows".
- An existing export elsewhere in the codebase was named as the code to reuse.

What was assumed, and listed: the export has the columns the page shows; it is for admins only, like the page; a list too large to build in one request is out of the first version, and the requirements stage has to say what happens instead.

The improved prompt followed the Part 5 shape in full, with stops after the requirements and the design.

## Part 7 — Continuing earlier work

With `--from`, or when the conversation already holds requirements or a design for the same thing:

- The improved prompt starts at the next stage, and names the earlier file as the source of truth for what was already agreed.
- It says not to redo the agreed stages, and to raise a conflict if the code or a later finding contradicts them.
- The elements the earlier work already answers are not asked again.
- Read the earlier work for gaps before writing. A criterion that can't be tested, or a scenario with no criterion, goes into the prompt as something to settle first.

## Part 8 — Handing it to a lifecycle skill

`/sdlc-loop` and `/sdlc-fast` run these same stages, with a separate agent for each role and their own approval gates. When one of them is installed and the build is more than a small one, offer it.

For them the improved prompt is the spec, not the process:
- Keep everything from the title through `Limits`, then `Done when` and `Assumptions`.
- Leave out `How to work` and `Hand back`, since the skill brings its own process and its own report.
- Save it to `<scratchpad>/prompt-improve/<slug>.md`, or to the `--out` path, and pass that file with `--spec`.

## Part 9 — Checks for a build prompt

- Every scenario is written from the user's side, start to finish.
- Each stage states what it produces. None is a list of steps for how.
- Each stopping point names what is shown and what waits for a yes.
- The quality bar is stated, not implied.
- `Done when` can be run: it names a command, a table or something the user can try.
- Anything said about the repository was read from it, and the path is given.
- If the build touches something real outside, the prompt says how tests keep away from it.
- The requirements stage asks the runner to say first what the idea misses or gets wrong.
- Nothing from the angles pass became a feature the user didn't ask for, and no scenario brings in a capability they didn't name.

## Part 10 — Angles for a build

For Step 4, on top of the general angles in craft.md Part 7. Use the ones that fit the idea.

| Angle | What to ask of the idea |
|---|---|
| **A day of use** | What is the first use like, with nothing in it yet? The hundredth? Coming back after a month away? How is a mistake undone? |
| **Another person** | A second user, an admin, someone with no patience or a slow phone, someone who means harm. Does the idea hold for each one who could turn up? |
| **Failure** | No network, bad input, an action half done, two things at once, a lost device. What happens to the user's work? |
| **The data** | What is kept, where, for how long, and who can see it? How does it get out again (export, backup)? What happens when its shape has to change? |
| **Safety and privacy** | Sign-in, secrets, personal data. What could an outsider reach? Does a law or a store policy apply? |
| **Running it** | How is it deployed and updated? What does it cost each month? Who notices when it breaks? |
| **Growth and time** | Ten times the data or the users. A year from now. What has to be maintained, and by whom? |
| **Instead of building** | Does an existing tool, a library or a feature already in the codebase do this? Would a much smaller thing give most of the value? |
| **Fit** | Does it collide with something the codebase or the product already does? |
| **The bet** | Which assumption, if wrong, makes the whole thing pointless? How would the user know it worked? |

**Issues that turn up often in build prompts:**
- Two wishes that pull against each other: "works offline" and "syncs everywhere", "simple" and "does everything".
- A wish that can't be tested as stated: "fast", "intuitive", "secure".
- More work than it sounds: "from my phone" may mean a native app and a store review.
- A hidden dependency: a paid service, an API key, an account, someone else's approval.
- The feature this kind of product usually stands or falls on is absent.
- Something that can't be undone, with no confirmation or backup.

When a point comes from knowing how products of this kind usually go, say "usually". It is a prompt for the user to think, not a ruling.
