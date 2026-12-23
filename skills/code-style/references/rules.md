# The rules

Part 1 is how to use the rules. Part 2 is the 22 rules. Part 3 is what changes from language to language.

The style in one sentence: code a person can read once and change safely, with no more parts than today's need asks for, with classes that protect their own rules, and with tests that say what the code promises.

## Part 1 — Using them

**The project comes first.** A rule here is a default. Where the project has a clear style of its own, that style is the rule and the default is dropped.

**When two rules pull apart,** settle it in this order:

1. What the project has decided and written down.
2. What is easiest to read at the place where the code is used, not where it is defined.
3. Fewer parts: files, classes, layers, options.
4. Less repetition.

So a little repetition beats an abstraction that has to be looked up, and a plain function beats a pattern. An object-oriented practice wins over simplicity only when something that exists today needs it: a rule that could be broken, a second variant, a second caller. "We might need it later" is not a need.

**A rule is broken only when its "Broken when" is true** and none of its exceptions apply. A feeling that code could be nicer is not a finding.

**Left out on purpose:** formatting, import order and anything else a formatter or linter settles. Also which code needs a test, and how many: rules 18 to 22 are about how a test is written, and never about whether one is missing.

## Part 2 — The rules

### Functions

**1. One word per concept.** Use the project's domain word for a thing, the same one everywhere.
- Why: a reader who meets `customer`, `client` and `account` has to find out whether they are three things.
- Broken when: the same concept has two names, one name covers two concepts, or a name says something the code doesn't do.
- Not when: an outside API or protocol has its own word. Keep that word at the edge and translate there.

**2. One job, at one level.** A function either coordinates steps or carries out one.
- Why: switching between a business decision and the bytes underneath it makes both hard to follow.
- Broken when: a business decision sits in the same function as low-level detail such as parsing, building SQL or formatting output.
- Not when: the function is short and the detail is a line.

**3. Keep the main path flat.** Deal with the special cases first and leave, so that the normal case reads straight down.
- Why: each level of nesting is a condition the reader has to keep in mind.
- Broken when: the normal case sits inside conditions that could have returned, raised or continued early.
- Not when: both branches are equally normal, or the nesting follows nested data.

**4. Split for a name, not for length.** Extract a function when its name tells the reader something its body doesn't, or when there is a second caller.
- Why: ten three-line functions read in jumps are harder to follow than one thirty-line function read in order.
- Broken when: an extracted function has one caller and a name that only repeats its body, or a long function holds a block that has its own name in the domain.
- Not when: the split exists so that a decision can be tested without the outside world (rule 15).

**5. No boolean that switches behavior.** Write two functions, each named for what it does.
- Why: `save(user, true)` can't be read without opening `save`.
- Broken when: a true/false argument picks between two different jobs.
- Not when: the boolean is data that is stored or passed on (`active=True`), or it is an option of one job and is named at the call.

**6. Change something or answer something.** A function that looks like a question has no effect anyone could notice.
- Why: a reader calls `get_total()` twice without thinking about it.
- Broken when: a function named like a question, or used as one, also changes state.
- Not when: returning the result is part of the change: `pop()`, a create that returns the new ID. A cache nobody can observe is fine too.

### Simplicity

**7. Build for today's need.** Add an option, a parameter, a layer or a setting when something uses it.
- Why: unused flexibility is read, tested and worked around by everyone, and usually guesses the future wrong.
- Broken when: an option, parameter, hook, layer or setting has no current use, or every caller passes the same value. Code that nothing calls counts too, unless it is the start of work still in progress.
- Not when: it is part of an interface that other packages already use, or the task asks for it.

**8. An interface needs two implementations.** Write the concrete thing first.
- Why: an interface with one implementation is one more place to look, and it is shaped by only one case.
- Broken when: an interface, abstract class, factory or registry has one implementation or one product.
- Not when: the second implementation is a test fake that uses the interface to stand in for something outside the program, the framework requires the interface, or the project's architecture does.

**9. Extract on the third copy.** Two similar blocks can stay. At the third, give them one home, if they change for the same reason.
- Why: a wrong shared abstraction costs more to undo than a second copy costs to keep.
- Broken when: a third copy was added, or code that changes for different reasons was merged and now needs flags to tell its callers apart.
- Not when: the repeated thing is a fact, such as a tax rate, a key or a format. Give a fact one home at the second copy.

**10. Reuse first.** Look in the standard library, then the project's dependencies, then the project's own helpers.
- Why: a second way of doing the same job is how a codebase stops being consistent.
- Broken when: new code repeats something one of those already does.
- Not when: the existing one differs in a way that matters here, and the code says how.

### Classes

**11. A class earns its place.** Write one when it holds state that has rules, or when there are real variants. Otherwise write a function, or a plain record for data with no rules.
- Why: a class asks the reader to think about its lifetime and its state. That is worth it only when there is some.
- Broken when: a class has no state and no variants, so its methods could be functions; or the opposite, the same state is passed between several functions that each have to keep its rules; or the same switch on a type appears in two or more places.
- Not when: the framework asks for a class, or the language has no free functions and a static method is its way to write one.

**12. Always valid.** An object is complete when its constructor returns, and only its own methods change it. Each is named for what happens: `order.cancel()`, not `order.status = "cancelled"`.
- Why: if any code can set the fields, every reader has to check that the rules still hold.
- Broken when: code outside can put an object into a state its own rules forbid, or has to call things in the right order to make it usable.
- Not when: it is a plain record with no rules between its fields. Open fields are right for that, and getters and setters around them are noise.

**13. Behavior lives with its data.** The code that decides something from an object's fields belongs to that object.
- Why: a rule that lives outside gets copied to the next place that needs it.
- Broken when: a function works mostly on another object's fields to make a decision that is that object's business, or reaches through one object to another (`order.customer.address.country`) to do so.
- Not when: it is presentation, storage or transport, which the object shouldn't know about, or the object is a plain record.

**14. Compose to share code.** Inherit only when the subtype can stand in for its parent everywhere.
- Why: a parent used as a toolbox ties its children to every detail of it.
- Broken when: inheritance is there to reuse code, a subclass disables or contradicts something its parent promises, or the reader has to climb more than one level to find what happens.
- Not when: the framework's base class is the way in.

**15. Keep the outside world at the edge.** Decisions take values. The database, the network, the clock and files are read at the edge and passed in.
- Why: a decision that fetches its own data can't be tested or reused without the outside world.
- Broken when: business logic creates its own connection, client or clock, reads the environment in the middle of a decision, or is handed a callback so that it can reach outside itself. The caller does the outside step and hands over the result.
- Not when: it is a small script whose whole job is that input and output.

### Errors and comments

**16. Handle errors where you can act.** Catch one when you can recover, add something the caller needs, or turn it into a reply to the user. Otherwise let it rise.
- Why: an error that is caught and hidden comes back later, somewhere else, as a wrong result.
- Broken when: an error is caught and ignored, replaced by a default nobody asked for, or caught only to be raised again unchanged.
- Not when: ignoring it is the right answer, and a comment says why.

**17. Comments say why.** The code says what.
- Why: a comment that repeats the code is one more thing to keep true, and people stop reading the rest.
- Broken when: a comment restates the line below it, or a surprising choice has no comment.
- Not when: the project documents its public functions. Follow that.

### Tests

Rules 1 to 17 hold in test code too, with three differences. Repeated setup is fine when it lets a test be read alone, so rule 9 gives way to rule 20. A test helper or builder with one caller is fine when it hides setup that doesn't matter to the test. A fake may break rule 12, since it exists to be put into any state.

Where test files go and how they are named is the project's decision. Part 3 has the usual place for each language.

**18. One behavior per test, named for it.** The name says the situation and the result: `test_refund_leaves_out_shipped_lines`.
- Why: when a test fails, its name is the first thing read, and often the only thing.
- Broken when: a name gives only the function or a number (`test_refund`, `test_2`), a name says something the test doesn't check, or one test checks unrelated behaviors, so the first failure hides the rest.
- Not when: several checks describe one result, or the cases of one behavior sit in a table or a parametrized test, each with a name of its own.

**19. Test what a caller can see.** Call the code the way its users do, and check what comes back or what changes for them.
- Why: a test tied to how the code works inside breaks on every refactor and passes on a wrong result.
- Broken when: a test reads or sets private state, checks which internal functions were called or in what order, or exists only to run code without checking a result.
- Not when: the call to the outside world is the behavior, such as an email that is sent. Check that call at the edge.

**20. Input and expected value in view.** A reader sees what goes in and what should come out without opening another file. The expected value is written out.
- Why: a test is the nearest thing to a written promise. One that hides its input, or works out its answer the way the code does, promises nothing.
- Broken when: the expected value is computed with the same formula as the code, the value that decides the result sits in a shared fixture or a file far from the test, or a condition or loop decides what gets checked.
- Not when: setup that doesn't affect the result is in a helper, a builder or a fixture. That is where it belongs.

**21. Fake only the outside world.** Replace the database, the network, the clock and files, which rule 15 keeps at the edge. Use the project's own code as it is.
- Why: a test that replaces the project's own code checks the replacement, and keeps passing when the real code breaks.
- Broken when: a test replaces one of the project's own classes or functions, or part of the thing it tests, or a fake answers in a way the real thing never would.
- Not when: the real one is slow or gives a different answer each run, and the test says so.

**22. Every test runs alone.** Each test builds what it needs and leaves nothing behind.
- Why: a test that needs another to run first fails for no visible reason when the order changes or it is run by itself.
- Broken when: a test passes only after another one ran, tests share data that one of them changes, or a test leaves files, rows or settings behind.
- Not when: something costly is built once and only read by the tests that share it.

## Part 3 — What changes by language

The reasons hold in every language. What the rule looks like in code doesn't. Use the row that fits when wording a rule for a project, and check the project's language version before naming a feature.

| Language | Differences that matter |
|---|---|
| **Python** | Module functions are the default home for logic. Plain records are dataclasses, frozen when nothing changes them. Use a property only when there is a rule behind it. A `Protocol` counts as an interface for rule 8. Rule 5: make an option keyword-only. |
| **TypeScript, JavaScript** | Module functions and plain objects first. A union of object types with a tag, checked for every case by the compiler, is the usual way to write variants, so one exhaustive `switch` in each operation doesn't break rule 11. Rule 5: an options object with named fields. |
| **Go** | There are no classes. Rule 11 is about when a struct gets methods and when a function is enough. Small interfaces are declared where they are used, and only when needed. Rule 14 is embedding: don't embed to borrow methods. Rule 16: return errors with context added by `%w`. `if err != nil { return err }` is the normal way to let one rise, and isn't a rethrow. |
| **Java, C#** | Every function needs a class, so a static method or a small service is the plain function. Records hold data with no rules. Rule 8 matters most here: no interface named after its only class. Make a class final or sealed unless it was designed to be extended. |
| **Kotlin, Swift** | Top-level functions exist: use them. Data classes or structs are the records. Sealed classes or enums with values are the variants. |
| **Ruby** | Everything lives on an object, so a module function or a small plain object is the plain function. Rule 14 covers mixins: a mixin used as a toolbox is inheritance. |
| **Rust** | No inheritance. Rule 14 doesn't apply, and rule 8 is about traits with one implementor. An enum is the usual way to write variants. Rule 16: `?` lets an error rise. |
| **Functional languages** | Rules 11 to 14 become: make invalid values impossible to build, and keep functions beside the type they work on. |

For a language that isn't here, keep the reasons and ask what its own standard library does.

**Where tests usually go.** Use this for a project that has no tests yet. A project that has tests follows its own layout.

| Language | The usual place and names |
|---|---|
| **Python** | A `tests/` folder that mirrors the package, one `test_<module>.py` for each module. Functions under pytest, `TestCase` classes under unittest: use the runner the project has, and unittest when it has none, since it needs no install. |
| **TypeScript, JavaScript** | `<name>.test.ts` beside the source file, or in a `__tests__` folder next to it. `describe` names the unit, and each `it` reads as a sentence. |
| **Go** | `<name>_test.go` beside the source, in the same package. A table of named cases run with `t.Run` is the usual form, and each case is one behavior for rule 18. |
| **Java, Kotlin** | `src/test/` mirroring `src/main/`, one `<Class>Test` for each class. |
| **C#** | A `<Project>.Tests` project that mirrors the namespaces, one `<Class>Tests` for each class. |
| **Swift** | A `Tests/<Module>Tests/` folder, one `<Type>Tests` for each type. |
| **Ruby** | `spec/` mirroring `lib/` or `app/`, one `<name>_spec.rb` for each file. `describe` and `it` read as a sentence. With Minitest: `test/` and `<name>_test.rb`. |
| **Rust** | Unit tests in a `#[cfg(test)] mod tests` at the end of the file they test. Tests of the public API in `tests/`. |

Tests that cross several modules, such as end-to-end tests, get a folder of their own, named for what they are.
