# Writing the prompt

What holds for every prompt, whatever its topic. Part 1 lists what any prompt needs. Part 2 is how to write for a model. Part 3 is what to leave out. Part 4 covers assumptions and open questions. Part 5 is the checks before the prompt is shown. Part 6 is what to do when the prompt is already good. Part 7 is how to find what the prompt missed, the issues in it, and the angles it doesn't take.

The reader of the improved prompt is a current Claude model, in a session that has seen none of this conversation. It is capable and it follows what it is told closely. That cuts both ways: context it is given gets used, and a careless sentence gets applied too.

## Part 1 — What every prompt needs

| Element | The question it answers | What happens without it |
|---|---|---|
| **Goal** | What should exist, or be known, when the work ends? | The runner picks a goal, usually a smaller and safer one. |
| **Why** | What is it for? | Judgment calls go to the generic answer, since nothing says which trade-off matters. |
| **Context** | What can't the runner see: where the work happens, what exists already, who uses it? | It rediscovers what it can and guesses the rest. |
| **Limits** | What must stay as it is, and what is out of scope? | It does more than was wanted, or changes something it shouldn't. |
| **Done** | How can either side tell it is finished? | It stops when the work looks finished, which isn't the same thing. |
| **Hand back** | What should come back, and in what form? | The thing the user wanted is buried in a long reply, or missing. |
| **Stopping points** | At which specific moments should it stop and check with the user? | It asks about everything, or about nothing. |

A topic file adds elements of its own. These seven still apply.

Not every prompt needs a line for each. A small job can state the goal, one sentence of context and what done looks like, and be complete.

## Part 2 — How to write it

1. **Say what you mean, at normal volume.** No capitals for emphasis and no stack of "must" and "never". A real constraint is stated once, with its reason.

   | Instead of | Write |
   |---|---|
   | `NEVER touch the auth module!!` | `Leave the auth module as it is. Another team owns it and is partway through a migration.` |
   | `IMPORTANT: you MUST write tests` | `Each acceptance criterion gets a test.` |

2. **Don't hedge a requirement.** "Try to", "if possible" and "ideally" are read as permission to skip. If the thing is required, say it plainly. If it is optional, say "optional".

   | Instead of | Write |
   |---|---|
   | `Try to keep the old API working if possible` | `Keep the old API working: three other services call it.` |

3. **Describe the outcome, not the method.** Say what each stage must produce and how to check it. Number the steps only where the order matters. The runner's own plan for the middle is usually better than one written in advance.

4. **Give the reason with the rule.** A reason lets the runner handle the case the rule didn't foresee. "Don't add dependencies" stops it. "Don't add dependencies, because the deploy image is built offline" lets it see that a vendored file is fine.

5. **Say what to do.** "Write for someone who knows SQL and has never seen this schema" works better than a list of things to avoid. Keep a "don't" when it guards something real, and give its reason.

6. **Put the fact where the adjective was.** "High quality", "robust" and "user-friendly" tell the runner nothing. The fact behind the word does: who uses it, how often, and what a failure would cost.

7. **Use the user's names, and point to files.** Keep their words for their things. Give a path for the runner to read, not a pasted copy that will go stale. Explain an internal name once, where it first appears.

8. **Use examples only when the shape of the output matters.** A single example gets copied, length and tone included. Give two that differ, and say they are illustrations.

9. **Use sections for reference material and prose for behavior.** Context, scope and done-conditions read well under short headings. How to work reads better as sentences that carry their reasons. A wall of bullets makes every item look equally important.

10. **Let the gaps set the length.** The prompt is as long as the missing context demands. Don't add to it to look complete, and don't cut context to look tidy.

11. **Name the stopping points.** "Stop and show me the requirements before you design anything" can be followed. "Check with me on anything important" either stops the work constantly or never.

12. **One prompt, one job.** Two jobs become two prompts, in the order they have to run.

## Part 3 — What to leave out

- **Thinking instructions:** "think step by step", "plan before acting", "use a scratchpad". The runner plans without being told, and these make it write its reasoning out twice.
- **Generic virtues:** "be thorough", "be accurate", "be careful", "don't be lazy". If care is needed somewhere, name the action that needs it and what goes wrong: "Deleting rows can't be undone, so list the IDs and wait for my yes."
- **A role with nothing behind it:** "You are a world-class engineer". One line of role does no harm, but it doesn't replace context.
- **Word and bullet counts,** unless a real limit exists, such as a form field. Say who will read the result and what they need from it: "a summary I can read in a minute, before a meeting".
- **Talk of grading:** scores, hidden tests, rewards, penalties. State the requirement itself.
- **Strategy tips:** "it's usually best to start with…". If removing the sentence wouldn't change what is allowed or how success is judged, it is advice, and the runner's own approach is usually better.
- **Repetition for emphasis.** Say it once, in the right place. One short recap of the few key limits at the end of a long prompt is fine.
- **Anything about this conversation:** "as discussed", "the file above", "like last time".
- **Secrets:** keys, tokens, passwords. Name where the runner will find the credential, never the credential.

## Part 4 — Assumptions and open questions

**An assumption** is anything in the improved prompt that the user didn't say and no file showed. A fact read from the repository is not an assumption: it is stated as a fact, with its path.

- Write the body of the prompt as if the assumption holds, so the prompt reads cleanly.
- List every assumption once, in an `Assumptions` section at the end, each naming what it affects.
- Open that section with a sentence to the runner: these were assumed when the prompt was written and the user hasn't confirmed them, so carry on with them and repeat them back at the first stopping point.

**The user's voice.** The improved prompt is written as the user speaking, so everything in it reads as theirs. Three things are easy to invent that way without noticing:
- a reason: "I want this because…"
- an audience: "my team will read it"
- a belief: "I suspect…"

Each is an assumption like any other. If the user didn't say it and nothing that was read shows it, leave it out, or write it plainly and list it under `Assumptions`. A prompt with no `Why` section is better than one with an invented reason.

**An open question** is something that matters and isn't safe to assume: a choice that touches money, personal data, security, or anything that can't be undone, or one where the two likely answers lead to different work. It goes into the prompt as a question the runner has to put to the user before the stage it affects. Keep these few. A prompt with ten open questions hasn't been improved, it has been turned into a form.

When showing the improved prompt, the same assumptions and open questions are listed below it, so the user can correct them before anything runs.

## Part 5 — Checks before showing

1. **Nothing lost.** List what the original asked for. Each item is in the improved prompt, under the user's own name for it.
2. **Nothing smuggled in.** Each addition traces to the user, to a file that was read (its path is in the prompt), or to the `Assumptions` section. Check the reasons, the audience and the beliefs written in the user's voice one by one.
3. **It stands alone.** Read it as someone who has only this text. There is no "as above" and no reference to the conversation, and every path it names exists.
4. **Done is checkable.** Each done-condition is something that can be looked at or run.
5. **The sentence test.** For each sentence: would the runner do anything differently without it? If not, cut it.
6. **Volume.** No capitals for emphasis, no hedged requirements, no generic virtues, nothing from Part 3.
7. **One job.**
8. **The points.** Each point from Part 7 is specific to this prompt and says what follows from it. None added a feature, dropped one or answered the question.
9. **The topic's checks,** from its file.

## Part 6 — When the prompt is already good

A prompt is already good when a stranger could read it and say what to deliver, where, and how they would know it was done.

Then:
- Say so in a line.
- Offer at most one or two additions, and only ones that would change the result. Usually that is a done-condition or one piece of context.
- Don't restructure it into the topic's shape for the sake of shape. Don't lengthen it.
- Still look at it from other angles (Part 7). A prompt that says exactly what to deliver can be asking for the wrong thing.

A lookup question ("which port does Postgres use?") and a small, fully specified change ("rename `getUser` to `fetchUser` in `src/api/`") are in this group. So is a prompt the user has clearly worked on already.

## Part 7 — Missed things, issues and angles

Parts 1 to 6 make a prompt complete. This part asks two different questions: is it asking for the right thing, and what hasn't the user seen?

**How to look.** Take the idea or the question as it stands and look at it from each position below, and from the topic file's own angles. For each, ask what would go wrong, or what the prompt would have to say, if that position mattered here. Most positions will turn up nothing for a given prompt. That is expected.

| Angle | What to ask |
|---|---|
| **Other people** | Who else touches this or is affected by it, besides the person in the prompt? |
| **When it goes wrong** | What is the most likely way this fails, and what happens then? |
| **The opposite** | What is the case against doing this, or against the answer the user expects? |
| **The cheaper way** | Does something that exists already do most of this? Would a smaller version do, or doing nothing? |
| **Later** | What does this look like after a month of use, or a year? What has to be kept up? |
| **The hidden part** | What does this quietly depend on: an account, a permission, a cost, someone else's work? |
| **The real goal** | What is the user trying to get to, and is this the shortest way there? |

**The three kinds of point.**
- **Missed:** something important the prompt doesn't mention, which this kind of work usually turns on.
- **Issue:** a problem in what was asked. Two wishes that pull against each other. Something that can't be tested as stated ("fast", "intuitive") or is much bigger than it sounds. A hidden dependency. A risk to data, money or other people. A question that assumes its own answer.
- **Angle:** a way of looking at it that the prompt doesn't take. Another person, the opposite case, doing nothing, a year from now.

**What makes a point worth raising.** It is specific to this prompt, and it could change what gets built or concluded, or cause rework or harm. A generic reminder is not a point.

| Not a point | A point |
|---|---|
| "Consider security." | "The export would include email addresses, and the prompt doesn't say who may download it." |
| "Think about scale." | "The prompt says 'all users'. If that list can reach millions of rows, one request won't hold it, and the prompt doesn't say how large it gets." |
| "Have you considered alternatives?" | "The spreadsheet's own publish-as-CSV link does this with no code, if the data may be public." |
| "Is this the right question?" | "The question asks why remote teams struggle, which assumes they do. The prompt now asks the research to test that first." |

**How many.** The few that matter: usually three to six, fewer for a small prompt. Rank them, and drop the rest. If nothing important turns up, say so in one line. A list padded to look thorough teaches the user to skip it.

**What a point may do.** It raises something, and the user decides.

| The point | Where it goes |
|---|---|
| It changes what is being asked for, and only the user can choose | A question to the user. If it isn't asked, it is shown, and written into the prompt as an open question when the work can't safely go on without an answer |
| The runner can cover it if told to | Into the prompt, as something to cover: a failure case to specify, a risk the design has to answer, a view the research has to test. It is listed under "What changed" |
| The user should know it, and it changes nothing in the prompt | Shown to the user only |

A point never adds a feature, drops one or answers the question. The line between covering and adding: "say what happens to my history if I change phones" asks the runner to deal with a case, and is fine. "Sync my history across phones" is a new capability, and is the user's to ask for.

A safeguard is a capability too: a dry run, a log, a confirmation, a backup, an undo. When the risk is real, write the risk into the prompt for the runner to answer ("say how a wrong deletion is prevented or undone"), name the usual safeguards as options if that helps, and tell the user. Don't write the safeguard in as a requirement the user made. A stopping point before a change that can't be undone is different: that is a place to wait for the user's yes, and the prompt can always have one.

**How to write one.** The kind, the point in a sentence, why it matters here, and what was done with it.

> **Missed** — Your history would live only in the phone's browser, so clearing the browser or changing phones erases it. Yours to decide: the prompt asks the requirements to say what happens, and doesn't add sync or export.

**Honesty.** These points come from general knowledge of this kind of work and from what was read, not from research. Write "usually" where that is the honest word. When a point hangs on a fact you don't have, say which fact. Don't state as true about the user's project anything that wasn't read.

**In a research prompt** a point is about the question: how it is framed, what it leaves out, whose view is absent, what it can't settle by reading. It never states a finding. "Most of the cost is usually in recovery" is an answer. "The note counts only the build cost, and says nothing about running it" is a point.
