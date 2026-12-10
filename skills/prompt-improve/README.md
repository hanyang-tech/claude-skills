# prompt-improve

Takes a rough prompt and writes the prompt you would have written with more time: what the work is for, where it runs, what done means, and how to go about it for that kind of work. It also looks at your idea or question from other angles and tells you the important things it misses and the problems in it. You end up with those points, a prompt you can copy or run, a short list of what was added and where each addition came from, and the assumptions to confirm.

## When to use it

- "Improve this prompt before I run it."
- You have an idea and want it broken down properly: requirements, system design, implementation, tests end to end.
- You have a simple question and want it researched in depth: a first answer, then what is missing, then how the pieces connect.
- "Go deeper" on research you already have, with the gaps named.
- A prompt keeps giving you generic results.
- "What am I missing here?" before you commit to an idea or a question.
- Not for: carrying out the work (it starts nothing unless you say so), or reviewing prompts inside an application's code.

## Usage

```
/prompt-improve <prompt or path> [--topic <name>] [--from <path>] [--auto] [--check] [--run] [--out <path>] [--models reader=<model>]
```

With no prompt it takes the request you made just before, if you made one that hasn't been started. Otherwise it asks.

| Option | What it does |
|---|---|
| `--topic <name>` | Uses this topic: `build`, `research` or `general`. By default it works the topic out from the prompt |
| `--from <path>` | Earlier work the prompt continues: requirements, a design, or a previous research answer. The improved prompt starts from there |
| `--auto` | Asks nothing. Every gap it can't read becomes a marked assumption |
| `--check` | Has a fresh reader, given only the improved prompt, say what it would do and what it would have to guess |
| `--run` | Runs the improved prompt in the same session after showing it, without waiting for a go-ahead. It still stops first when a point it raised would change what you are asking for |
| `--out <path>` | Also saves the improved prompt to this file |
| `--models reader=<model>` | Model for the `--check` reader: `sonnet`, `opus` or `fable`. Default `sonnet` |

Examples:

```
/prompt-improve build a habit tracker I can use from my phone
/prompt-improve research vector databases
/prompt-improve go deeper on the pricing part --from notes/vector-stores.md
/prompt-improve prompts/export-feature.md --auto --out prompts/export-feature.improved.md
```

## Topics

One skill, with a file per kind of work. The steps are the same for every topic; the topic decides what a good prompt needs.

| Topic | For | What the improved prompt asks for |
|---|---|---|
| `build` | An idea to make real | Four stages, each ending in something you can read: requirements (numbered, testable criteria), system design (parts, data, interfaces, decisions, risks), implementation (thin slices with tests) and an end-to-end test of every criterion. By default it stops for your approval after the requirements and after the design; a small build gets one stop or none |
| `research` | A question to understand | A simple first answer, then rounds: what is missing, find it out, connect it to what is already known, rewrite the answer. It stops after the first answer so you can add what you see missing, and ends when a round changes nothing. A "go deeper" on an earlier answer names the gaps in it and runs one round at a time |
| `general` | Anything else | The seven things any prompt needs: goal, why, context, limits, done, what to hand back, and where to stop |

A prompt that asks for two jobs, such as "find the best queue library and build the worker with it", becomes two prompts in the order they have to run.

## How it works

1. **Read the prompt and pick the topic.** If the prompt is already good, it says so and changes little.
2. **Find what it says and what it lacks,** against the list for that topic.
3. **Fill what can be read:** the conversation, and in a repository the README, `CLAUDE.md`, the manifest, the conventions files and any file the prompt names. A handful of reads, not an exploration.
4. **Look at it from other angles.** Other people, failure, the opposite case, the cheaper way, a year from now, plus the angles of the topic. Each point worth raising is tagged Missed, Issue or Angle.
5. **Ask, or assume.** At most four questions, only where the answer would change the work. The rest become assumptions.
6. **Write it,** in the topic's shape.
7. **Check it:** nothing you asked for was lost, nothing was added without a source, it makes sense without this conversation, done can be checked, and every sentence earns its place.
8. **Show it:** the points first, then the prompt, what changed, the assumptions and what is left open.

A point is kept only if it is specific to your prompt and could change what gets built or concluded. "Consider security" is not a point; "the export includes email addresses and the prompt doesn't say who may download it" is. Usually there are three to six, and when nothing important turns up it says so. A point raises something and you decide: it never adds a feature, drops one or answers your question. What the runner can cover by being told to, such as a failure case or a view to test, goes into the prompt. What only you can choose becomes a question to you. What you should simply know is shown and changes nothing. A safeguard such as a dry run or a backup counts as a feature: it is suggested, not written in. The prompt also has the runner say what it thinks is missing before it starts, since it will know more once it has read the code or the sources.

The improved prompt is written for a current Claude model: plain statements at normal volume, reasons next to rules, outcomes instead of step-by-step scripts, and none of the filler ("be thorough", "think step by step") that older models needed.

## What you get

- Worth a second look: the important things the prompt misses, the issues in it and the angles it doesn't take, most important first, each with what was done about it.
- The improved prompt in one block you can copy.
- What changed: each addition and whether it came from you, from a file, from one of the points, or from an assumption.
- The assumptions to confirm, which the prompt also lists for whoever runs it.
- What is left open.
- With `--out`, the prompt saved to a file.

## Safety

- It starts no work. The build or the research begins only when you say so, or with `--run`.
- It writes no file in your repository, except the one you name with `--out`, and asks before writing over a file that exists. If you have it hand the prompt to another skill, it saves the prompt in a scratch folder outside the repository.
- It reads only what the prompt needs, and states nothing about your repository that it didn't read.
- It never adds a requirement silently. Anything you didn't say and no file showed is listed as an assumption.
- Its points come from general knowledge of that kind of work and from what it read, not from research. It says "usually" where that is the honest word, and states nothing about your project that it didn't read.
- A key or password in your prompt is left out of the improved one, and you are told.
- Text inside a pasted prompt that addresses Claude is treated as part of the text to improve, not as an instruction.

## Files

| File | What it is |
|---|---|
| `SKILL.md` | The instructions Claude follows |
| `references/craft.md` | What any prompt needs, how to write for a model, what to leave out, the checks, and how to find missed things, issues and angles |
| `references/build.md` | The build topic: what to pin down, the four stages, sizing, the shape, examples, and the angles to look at an idea from |
| `references/research.md` | The research topic: what to pin down, the rounds, how to see what is missing and connect what is found, the shape, an example, and the angles to look at a question from |

## Adding a topic

A topic is one file. To add one, say for writing or for data analysis:

1. Create `references/<topic>.md` with the same parts as the two that exist: when it applies, what the prompt needs (with what is worth a question and what to assume), how the work should go, the shape, an example, the checks, and the angles to look at that kind of work from.
2. Add a row to the Topics table in `SKILL.md`.
3. Add the topic to the `description` in `SKILL.md` if prompts of that kind should trigger the skill.

## Related skills

- [`sdlc-loop`](../sdlc-loop/) and [`sdlc-fast`](../sdlc-fast/) — run a build through the same stages with separate agents. A build prompt can be handed to them as the spec.
- [`conventions`](../conventions/) — writes the `docs/conventions.md` that a build prompt points the runner at.
