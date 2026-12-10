# Research prompts

For a prompt that asks for something to be understood: a question, a comparison, an investigation, an explanation, a decision to inform. Part 1 says when this topic applies. Part 2 lists what the prompt needs. Part 3 is the rounds. Part 4 is how to see what is missing, and Part 5 how to connect what is found. Part 6 covers sources. Part 7 is the shape to write, Part 8 an example, Part 9 a prompt that continues earlier research, and Part 10 the checks. Part 11 is the angles to look at a question from.

The idea behind this topic: good research rarely arrives in one pass. It starts with a simple answer, and then gets less wrong. Each round asks what the current answer is missing, finds that out, and works out how the new pieces relate to the old ones. A rough prompt asks the question once and gets the first pass. The improved prompt asks for the rounds, and says when to stop.

## Part 1 — When it applies

**Signals:** "research", "look into", "find out", "compare", "what are the options for", "how does … work", "why does", "is it true that", "explain", "what should I know about"; a question, a topic, or a decision that needs informing.

Research inside a codebase ("how does sign-in work here?") is this topic, with the repository as the source.

**Not this topic:**
- A question with a lookup answer ("which port does Postgres use?"). The prompt is fine as it is. Say so.
- A request to make something. That is `build`, even when it needs some reading first.

## Part 2 — What the prompt needs

On top of the seven elements in craft.md Part 1.

| Element | What to pin down | Where to read it | Worth a question when | Otherwise assume |
|---|---|---|---|---|
| **The question** | As the user asked it, then sharpened: what exactly, about what, where and when. Sharpening narrows the question. It doesn't add a second one | The prompt | It could mean two different things | The most common reading, stated |
| **What it is for** | The decision or use behind it: choosing, learning, writing, deciding what to build | The prompt, the conversation | Usually. It sets the depth and what "enough" means | To understand it well enough to explain it and to decide what to look at next |
| **Starting point** | What the user already knows, believes or suspects | The conversation | The user seems to hold a view already | Someone informed who is new to this area |
| **Scope** | The period, place, field or system, and what is out | The prompt | The topic is wide enough that a full answer would be a book | The present day, and the part of the topic nearest the user's purpose |
| **Sources** | Where to look, what counts, and how recent it has to be | The prompt, files and links it names | A particular source is required or ruled out | Primary sources first. Anything that changes fast is checked for its date |
| **Depth** | How many rounds, and when to stop | The prompt | Rarely | Until a round changes nothing, and at most four rounds |
| **Steering** | Whether to stop after the first answer so the user can add what they see missing | The prompt | Rarely | One stop, after round 0 |
| **Hand back** | The answer first, then what it rests on | The prompt | The result feeds a document or a meeting with its own format | The answer, the map, what changed in each round, and what is still open |

Don't ask the user anything the research itself is meant to find out. "Which databases should I compare?" is part of the research, unless the user already has a list.

## Part 3 — The rounds

**Round 0: the simple answer.** A few sentences that answer the question the way someone who knows the area would at a whiteboard. Under it, the handful of claims the answer rests on, each marked:
- **known**, with its source
- **believed**, widely said, not checked
- **guessed**

Round 0 is what every later round improves. Writing it first shows what is actually uncertain, which is rarely what looked uncertain before starting.

**Each round after that** does four things.

1. **What is missing?** Read the current answer through the lenses in Part 4 and list the gaps. Pursue the ones whose answers could change the conclusion or the decision it feeds. Set the others aside in a short list, with a word on why.
2. **Find out.** Each finding is recorded with its source, its date, and how sure it is.
3. **Connect.** Place each finding against what is already there, using Part 5: what it causes, depends on, contradicts, explains or resembles. A finding that connects to nothing and doesn't bear on the question is set aside.
4. **Rewrite the answer.** Not append to it. The answer is rewritten so it is true to everything known now, with a line or two on what changed and which finding changed it.

**Stop** when a round leaves the answer unchanged, or at the round limit. If the answer is still changing at the limit, say what is still moving.

Why the answer is rewritten each round: a pile of findings is not an answer. The reader wants the best current answer and the trail that led to it, and those are two different things to hand back.

## Part 4 — What is missing

A lens is a way of looking at the current answer, not a form to fill in. The prompt names the ones that fit its question. It doesn't make the runner march through all of them.

| Lens | The gap it finds | The question it puts to the current answer |
|---|---|---|
| **Terms** | A word used loosely, or in two senses | What exactly does this word mean here, and do all the sources mean the same thing by it? |
| **Mechanism** | A "what" with no "how" | How does this actually happen? |
| **Numbers** | A claim with no size | How much, how often, out of how many, compared with what? |
| **People** | Nobody in the picture | Who does this, who gains, who pays, who decides? |
| **Time** | No history and no direction | How did it get this way, what changed recently, where is it heading? |
| **Edges** | Stated as always true | Where does this stop being true? |
| **Alternatives** | One explanation, or one option | What else could explain it? What are the other options, and why not those? |
| **Disagreement** | No opposing view | Who disagrees, and what is their strongest point? |
| **Consequences** | Only the first effect | And then what? What does this make easier, harder or necessary? |
| **Evidence** | Resting on one source, or on repetition | What is this resting on? Is it one source repeated by many? |
| **Unknowns** | A picture that looks complete | What does nobody know yet? |
| **The asker** | A general answer to a particular need | What about this user's situation changes the general answer? |
| **Viewpoints** | One side's account of it | Whose view is this, and how does it look to the others involved? |

## Part 5 — Connecting the dots

Findings become understanding when they are related to each other. The links worth looking for:

| Link | What it says |
|---|---|
| **causes** | A leads to B. |
| **depends on** | A only holds, or only works, if B does. |
| **contradicts** | A and B can't both be true as stated. Then: which one holds, or under what condition does each? |
| **explains** | One finding accounts for several others that looked separate. |
| **same pattern as** | It works like something in another area. Useful, and marked as an analogy. |
| **part of** | A is one case of B. |
| **trades off against** | More of A means less of B. |
| **missing link** | A and C are established, and nothing says what connects them. Go and look for B. |

**The map.** The claims the answer rests on, each with an ID, its source, how sure it is, and its links to the others. A list or a table is enough. It is part of what is handed back, so the user can see why the answer is what it is and where it is thin.

Two things to keep honest:
- **A contradiction is a finding.** Don't average two sources that disagree. Say that they disagree, and work out why.
- **A story where everything connects is suspect.** Mark which links a source shows, and which are the runner's own inference.

## Part 6 — Sources

- Fact, inference and guess are marked as what they are.
- Each source comes with its date. A primary source beats a summary of it.
- For anything that changes fast, check the date and say how old the information is.
- A claim that couldn't be verified is said to be unverified. "I couldn't find out" is a result.
- Research in a codebase cites `path:line`, and runs nothing that changes anything.

## Part 7 — The shape

Sections that would be empty are dropped. The wording inside each section is written for this prompt.

````markdown
# <The question, sharpened>

<The question as I first asked it, in my words.>

## What this is for
<The decision or use behind it. Who will read the answer, and what they already know.>

## Where I'm starting from
<What I already know or believe, and what I suspect. Test these; don't take them as given.>

## Scope
In: <the period, place, field or system>
Out: <what to leave alone>

## How to work
Start simple, then deepen in rounds.

**Round 0.** Give me the simple answer in a few sentences, as you would at a whiteboard. Under it, list the claims it rests on and mark each as known (with its source), believed or guessed. Then list what looks missing, and tell me if you think I am asking the wrong question. Stop there and show me, so I can add what I think is missing.

**Each round after that:**
- Decide what the current answer is missing. <Name the three to five lenses that fit this question, in plain words, such as: terms used loosely, claims with no numbers, where it stops being true, who disagrees.> Pursue the gaps that could change the answer or my decision, and list the ones you set aside.
- Find out. For each finding, record its source, its date and how sure you are.
- Connect each finding to what is already there: what it causes, depends on, contradicts, explains or resembles. Where two findings conflict, work out which holds, or when each does. Where two things are established and nothing links them, look for the link.
- Rewrite the answer so it is true to everything known now, and tell me in a line or two what changed and what changed it.

Stop when a round changes nothing in the answer, or after <n> rounds. If it is still changing then, say what is still moving.

## Sources
<Where to look, and what counts. How recent it has to be.>
Mark what is fact, what is your inference and what is a guess. If you can't find something out, say so.

## Hand back
1. The answer as it stands, first.
2. The map: the claims it rests on, each with its source, how sure you are, and how it links to the others.
3. What changed in each round.
4. What is still open, and what to look at next.
<Who reads it and what they need from it.>

## Assumptions
These were assumed when this prompt was written and I haven't confirmed them. Carry on with them, and repeat them back to me when you show round 0.
- <assumption, and what it affects>
````

## Part 8 — Example

An illustration of the size and the kind of additions. The wording and the choices belong to this one prompt and shouldn't be reused.

The prompt was: `research vector databases`.

Two questions were asked, because their answers change everything else: what is it for, and what do you already think? The user said they were choosing one for a documentation search feature in a product that already runs on Postgres, with about two million passages that might grow fivefold. The answer was for them and one other engineer, who both know Postgres well and have never run a vector store. And they suspected the Postgres extension would be enough at that size. Everything in the first four sections below comes from those answers, which is why only two assumptions are left.

````markdown
# Which vector store should we use for documentation search, at about two million passages?

I first asked: "research vector databases".

## What this is for
We are adding search over our documentation to a product that already runs on Postgres. I have to pick where the embeddings live, and I'd like to make the choice once. The answer is for me and one other engineer. We know Postgres well and have never run a vector store.

## Where I'm starting from
I suspect the Postgres extension is enough at our size and that a separate database would be more to run than it is worth. Test that; don't take it as given.

## Scope
In: options that work today for about two million passages, growing perhaps five times. Self-hosted and managed.
Out: training or choosing the embedding model. Image and audio search.

## How to work
Start simple, then deepen in rounds.

**Round 0.** Give me the simple answer in a few sentences, as you would at a whiteboard. Under it, list the claims it rests on and mark each as known (with its source), believed or guessed. Then list what looks missing, and tell me if you think I am asking the wrong question. Stop there and show me, so I can add what I think is missing.

**Each round after that:**
- Decide what the current answer is missing. For this question, look hardest at the numbers (recall, latency and cost at our size, not at a billion rows), at where each option stops working well, at what running it day to day involves, and at who disagrees with the common advice and why. Pursue the gaps that could change the recommendation, and list the ones you set aside.
- Find out. For each finding, record its source, its date and how sure you are. Vendor benchmarks count as claims, not as measurements.
- Connect each finding to what is already there: what it causes, depends on, contradicts, explains or resembles. Where two sources conflict, work out which holds, or when each does.
- Rewrite the answer so it is true to everything known now, and tell me in a line or two what changed and what changed it.

Stop when a round changes nothing in the recommendation, or after four rounds. If it is still changing then, say what is still moving.

## Sources
Official documentation and release notes, independent benchmarks with their method stated, and write-ups from teams running these at a similar size. This area moves quickly, so give the date of everything and prefer the last eighteen months.
Mark what is fact, what is your inference and what is a guess. If you can't find something out, say so.

## Hand back
1. The recommendation as it stands, first, with the one or two conditions that would change it.
2. The map: the claims it rests on, each with its source, how sure you are, and how it links to the others.
3. What changed in each round.
4. What is still open, and what we would have to measure ourselves.

## Assumptions
These were assumed when this prompt was written and I haven't confirmed them. Carry on with them, and repeat them back to me when you show round 0.
- Queries are text search by meaning, with filters on product and version.
- We would rather run one fewer system than get the last few percent of speed.
````

## Part 9 — Continuing earlier research

When an earlier answer exists, in the conversation or through `--from`, the user is asking for the next round, often in a few words: "go deeper", "what am I missing?", "connect this to what we found about pricing".

- The improved prompt names the earlier answer as the starting point and leaves round 0 out.
- **Before writing, read the earlier answer through the lenses in Part 4 and the links in Part 5,** and put what you see into the prompt as named gaps: "The answer says the extension is slower at scale and gives no number", "Cost and operational load both appear, and nothing says how they relate". Naming them is what makes "go deeper" a prompt the runner can act on.
- Whatever the user says is missing goes in first, in their words.
- Write each gap as an observation about the earlier answer ("gives no number for…", "doesn't say which users"), and each link to look for as a question ("how do recovery and running cost relate?"). Don't put a suspicion in the user's voice unless they stated it.
- **One round, then stop.** Someone who says "go deeper" is steering by hand. So by default the prompt asks for one round on the named gaps, the rewritten answer, and what the next round would look at, and then waits. List that as an assumption: the user can ask for several rounds in one go instead.
- Naming a gap is not filling it. The prompt says what to find out. It doesn't say what will be found.
- The rest of the shape is the same: find out, connect, rewrite the answer, say what changed.

## Part 10 — Checks for a research prompt

- The question as the user asked it is still in the prompt, next to the sharpened one.
- The sharpened question asks nothing the user didn't. A second question, such as "…and what should we do about it?", is added only when the stated purpose needs it, and then it is listed as an assumption.
- The prompt says what the answer is for.
- It asks for a simple answer first, for rounds, and for the answer to be rewritten each round.
- It has a stop rule.
- It asks for sources with dates, and for fact, inference and guess to be told apart.
- It doesn't contain the answer. Anything the user believes is listed as something to test.
- The lenses it names are the ones that fit this question, not the whole table.
- Round 0 asks the runner to say if the question looks like the wrong one.
- No point from the angles pass states a finding.

## Part 11 — Angles for a research question

For Step 4, on top of the general angles in craft.md Part 7. These look at the question, before any research is done. The lenses in Part 4 are for the runner, on the answer. Use the ones that fit.

| Angle | What to ask of the question |
|---|---|
| **The question behind it** | What will the user do with the answer? Would a different question get them there faster? |
| **What it assumes** | Does the wording take something as given? "Why does X fail" assumes it fails. "Which is best" assumes one is. |
| **Whose view** | Who would answer this differently: the people who do the work, those who manage it, those who sell it, those who study it, those it is done to? Which of them does the question leave out? |
| **The other side** | What would someone who disagrees with the expected answer say? What would change the user's mind? |
| **Levels** | Is this about one person, a team, an organization, a market? Now, or over years? The answer often differs by level. |
| **Next door** | Which neighbouring topic usually decides the matter, and isn't in the question? |
| **Reading against measuring** | Which part can't be settled by reading, and would need the user's own numbers or a trial? |
| **The sources** | Who writes most of what there is to read about this, and what do they gain? Who is missing from the record? |
| **Doing nothing** | If this informs a choice, is leaving things as they are among the options? |

**Issues that turn up often in research prompts:**
- The question assumes its own answer.
- It is really two questions: why something happens, and what to do about it.
- It has no edges, so any answer is a survey.
- A term in it means different things to different people.
- The user already holds a view, and the question is asked so as to confirm it.
- The useful answer depends on facts about the user's own situation that the question doesn't give.

A point here is about the question. It never says what the research will find.
