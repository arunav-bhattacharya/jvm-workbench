# Track pages against the new lessons

Each track page was compared with its lessons. A lesson wins over the track page.
Each entry gives the old text, the new text and the lesson that has the fact.

## conc

- Old: | Read-mostly data updated in place | `ReentrantReadWriteLock` (never upgrade read to write) |
  New: | Many long reads of data updated in place | `ReentrantReadWriteLock` (never upgrade read to write) |
  Lesson: conc-07: the read lock pays when each read is long, and it was slower than a plain lock for reads of one field
- Old: a start latch, more threads than cores, many operations, many rounds,
  New: a start latch, many threads, many operations, many rounds,
  Lesson: conc-13: 8 threads on 12 cores failed 20 runs of 20, so the rule on the number of cores is gone
- Old: the same as JSON; state and lock fields from JDK 25
  New: the same as JSON; on JDK 25 it has state and lock fields
  Lesson: conc-06, conc-13: the fields were seen on JDK 25, and the history of the versions is gone
- Old: A test checks a counter with 2 threads x 1,000 increments and has passed for a year. Which version of the test could actually catch a lost update?
  New: A test checks a counter with 2 threads x 1,000 increments and has passed for a year. Which version of the test finds the lost update in each run?
  Lesson: conc-13: the small test failed 0, 6 and 2 of 20 runs, so a repeated small test can also find the bug
- Old: With 1,000 increments the first thread often finishes before the second starts, so repeating the same test repeats the same lack of overlap. A start latch, more threads than cores, long runs and many rounds make the threads collide.
  New: With 1,000 increments the first thread often finishes before the second starts. On the test Mac, that small test failed 0, 6 and 2 of 20 runs, so a repeat finds the bug only with luck. A start latch, many threads, long runs and many rounds make the threads collide: 20 failures in 20 runs.
  Lesson: conc-13

## jmm

- Old: The last lesson shows how to go further with jcstress, a tool that runs tiny tests millions of times, outside Gradle.
  New: The last lesson names the tool for more proof: jcstress, which runs tiny tests millions of times, outside Gradle.
  Lesson: jmm-06: the box that builds a jcstress project is gone, and the lesson only describes the tool and links its README
- Old: Shared memory is the office whiteboard, and each core works from its own notepad and outbox tray, so a note on the whiteboard is not seen until someone looks up.
  New: Shared memory is the office whiteboard. Each core has an outbox tray, which always goes to the board, and a notepad, which no rule updates.
  Lesson: jmm-01: the old value lives in a register (the notepad), and the caches and the store buffer deliver the write
- Old: everyone checks it at the door, but changing it and counting visitors are two separate trips.
  New: each guard reads the sign itself, but a new count on the visitor board is a read and then a write.
  Lesson: jmm-03
- Old: | the label goes on the box's lid last |
  New: | deliver each earlier parcel before this one |
  Lesson: jmm-06
- Old: Test any code that leans on the lighter modes with jcstress, on ARM if you can, because x86 hides many ordering bugs.
  New: Test any code that leans on the lighter modes with jcstress, on an ARM computer and on an x86 computer, because x86 hides some ordering bugs.
  Lesson: jmm-06
- Old: use jcstress, ideally on ARM, for anything
  New: use jcstress, on ARM and on x86, for anything
  Lesson: jmm-06
- Old: Yes, even on x86; volatile accesses would forbid it
  New: Yes; only volatile accesses forbid it
  Lesson: jmm-06: no run or source of the lesson shows this result on an x86 computer
- Old: but a later read of a different variable may still pass it, and an x86 store buffer does exactly that. Only
  New: but a later read of a different variable may still pass it. On the test Mac, that came in 1 to 168 trials of 262,144. Only
  Lesson: jmm-06
- Old: Without that edge you have
  New: Without that link you have
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: ## The edges you use
  New: ## The links you use
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: | The reader does | Edge? |
  New: | The reader does | Link? |
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: Edges chain: if A
  New: Links chain: if A
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: a happens-before edge:
  New: a happens-before link:
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: Sleep is not an edge.
  New: Sleep is not a link.
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: With no edge, the JIT
  New: With no link, the JIT
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: Sleep creates no edge, and
  New: Sleep creates no link, and
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: sleep, which creates no edge at all
  New: sleep, which creates no link at all
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: a plain long has no edge at all
  New: a plain long has no link at all
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge
- Old: its read has no edge to the write
  New: its read has no link to the write
  Lesson: jmm-01 to jmm-06: the lessons say link, and not edge

## exec

- Old: the thrifty manager calls temporary cooks only when the rail is full
  New: the manager calls a temporary cook only when the rail is full
  Lesson: exec-02
- Old: cooks who chop all day, cooks who wait for the oven, a kitchen with two ovens
  New: cooks who only chop need one board each, cooks who wait for the oven share a board
  Lesson: exec-03: the kitchen with two ovens is gone
- Old: the burned steak's note rides to the pass; the kitchen timer; three flour suppliers
  New: the note on the ticket of the burned steak goes to the pass; three flour suppliers
  Lesson: exec-07: the picture of the kitchen timer is gone
- Old: a stuck Saturday night: name tags, the pinned note, closing the kitchen in order
  New: a busy night: cooks with no name, a note that stays with the waiter, two dishes in the oven when the light goes off
  Lesson: exec-09: the kitchen of the lesson has no Saturday night and no name tags
- Old: | two ovens cap the kitchen |
  New: | 40 threads in line for 10 connections |
  Lesson: exec-03: LittlesLawDemo with 10 connections
- Old: | a slow pizza oven mustn't hold every cook |
  New: | the walls inside a ship |
  Lesson: exec-03
- Old: Up to JDK 24, a common pool with fewer than 2 threads meant a new thread per task; JDK 25 always uses the common pool.
  New: On JDK 21, a common pool of one thread meant a new thread for each task; JDK 25 uses the common pool.
  Lesson: exec-06: the lesson has runs on JDK 21 and JDK 25 only
- Old: SumTask left = new SumTask(a, from, mid), right = new SumTask(a, mid, to);
  New: Fees left = new Fees(a, from, mid), right = new Fees(a, mid, to);
  Lesson: exec-08: the class SumTask is gone, the demo has the class Fees
- Old: val left = SumTask(a, from, mid)
  New: val left = Fees(a, from, mid)
  Lesson: exec-08
- Old: val right = SumTask(a, mid, to)
  New: val right = Fees(a, mid, to)
  Lesson: exec-08
- Old: (JDK 21+) | name tags |
  New: (JDK 21+) | each cook has the same white jacket and no name |
  Lesson: exec-09: the kitchen of the lesson has no Saturday night and no name tags
- Old: | the note pinned to the wrong jacket |
  New: | the note that stays on the jacket of the waiter |
  Lesson: exec-09
- Old: | the board by the pass |
  New: | the tickets on the rail |
  Lesson: exec-09
- Old: The thrifty manager calls extra threads only when the queue refuses a task,
  New: The pool starts extra threads only when the queue refuses a task,
  Lesson: exec-02
- Old: As in the kitchen with two ovens, the smallest limit on the path is the real ceiling.
  New: The smallest limit on the path is the real ceiling.
  Lesson: exec-03
- Old: `orTimeout` is the manager's kitchen timer. It completes the future with a `TimeoutException` and never touches the cook on the phone.
  New: `orTimeout` ends only the wait of the caller. It completes the future with a `TimeoutException` and never touches the thread that makes the call.
  Lesson: exec-07

## vt

- Old: a head waiter who calls his helpers back, and a note pinned to the order.
  New: and a head waiter who calls his helpers back.
  Lesson: vt-05: the picture of the pinned note is gone
- Old: | A waiter chopping onions, slip in his pocket | no time slicing: a virtual thread that computes keeps its carrier | 2, 4 |
  New: | A waiter who cuts onions, with the slip in his hand | no time slicing: a virtual thread that computes keeps its carrier | 2 |
  Lesson: vt-02
- Old: | An apron pocket with a pen in it | a `ThreadLocal` cache: one object per thread, so one per task with virtual threads | 4 |
  New: (line removed)
  Lesson: vt-04: the picture is gone (the fact stays in the table of traps and in the recap)
- Old: | A note pinned to the order | a scoped value: everyone on the order can read it, nobody can change it | 5 |
  New: (line removed)
  Lesson: vt-05: the picture is gone, and only the forks of a StructuredTaskScope read the value
- Old: | Blocking inside `synchronized` or `Object.wait()` | **pins** | unmounts |
  New: | Blocking inside `synchronized` | **pins** | unmounts |
  Lesson: vt-04: the lesson has no pin for Object.wait() on JDK 21
- Old: | File I/O | keeps the carrier; the scheduler adds a temporary one | same |
  New: | A file read | keeps the carrier | same |
  Lesson: vt-02: on the test Mac, the second thread got the carrier only after the read ended
- Old: 1. Run JDK 25.
  New: 1. Run JDK 24 or later.
  Lesson: vt-06
- Old: 3. Write down every limit the old pool gave you as a shared semaphore. / 4. Keep connection pools small, sized from the database and multiplied by the copies of the service. / 5. Replace `ThreadLocal` caches; move a request's details to arguments or scoped values. / 6. Keep heavy computing on a bounded platform pool. / 7. Put a deadline on every wait, then measure before and after with the same load test.
  New: 3. For each resource that the old pool protected, add one shared semaphore with a deadline. / 4. Replace `ThreadLocal` caches; move a request's details to arguments or scoped values. / 5. Keep heavy computing on a bounded platform pool. / 6. Keep connection pools small: each copy of the service has its own pool on the same database. / 7. Measure before and after with the same load test.
  Lesson: vt-06: five changes in this order, and the two habits after them
- Old: no global switch; `quarkus.thread-pool.max-threads` no longer caps those endpoints
  New: you mark each endpoint or class
  Lesson: vt-06: the lesson has only the annotation
- Old: and work that only computes gains nothing, because there is no time slicing.
  New: and work that only computes gains nothing, because the cores are its limit.
  Lesson: vt-01, vt-04
- Old: becomes one object per task, a new pen for every order.
  New: becomes one object per task.
  Lesson: vt-04: the picture of the pen is gone

## cap1

- Old: The capstone draws on all of Part 1, and calls back its pictures as it goes. Lesson 1 uses the bank's races, the vault key, Ana and Ben's frozen transfers and the stress test from Threads and the bugs they cause, and the sealed envelope from The Java Memory Model. Lesson 2 uses the kitchen with its cooks and order rail, Little's law and closing time from Thread pools and executors, and the cashier's key and the OPEN/CLOSED sign from the memory model. Lesson 3 uses the order slips, the grill tokens and the hot pan from Virtual threads.
  New: The capstone draws on all of Part 1. Lesson 1 uses races, locks, lock order and the stress test from Threads and the bugs they cause, and safe publication from The Java Memory Model. Lesson 2 uses bounded pools, Little's law and the shutdown order from Thread pools and executors, and happens-before and `volatile` from the memory model. Lesson 3 uses one virtual thread for each request, the shared semaphore and pinning from Virtual threads. The cheat sheet connects the pictures of those lessons to the ledger.
  Lesson: cap1-01 to cap1-03: the lessons do not use these pictures now. Their own pictures are safe-deposit boxes, a post office and a clinic
- Old: | the starting gun (Synchronizers) |
  New: | the door that opens on the first morning of a sale (Testing and debugging concurrent code) |
  Lesson: conc-13: the start latch is the door of the shop, and no lesson has a starting gun
- Old: | closing the kitchen in order (Pools in production) |
  New: | the kitchen closes before the billing (Pools in production) |
  Lesson: exec-09
- Old: | cooks waiting for tickets behind them (Pools in production) |
  New: | bill tasks that wait for tasks behind them in the queue (Pools in production) |
  Lesson: exec-09
- Old: | the takeaway ticket and the kitchen timer (the executors track) |
  New: | the takeaway ticket (the executors track) |
  Lesson: exec-04, exec-07: the kitchen timer is gone
- Old: | ledger pool threads | 8 | Little's law: 1,600 transfers a second x 5 ms journal write |
  New: | ledger pool threads | 8 | Little's law: 1,600 transfers a second x 5 ms journal write; with the 6.2 ms of the test Mac, about 10 |
  Lesson: cap1-02: 8 threads refused 791 to 815 of 4,800 transfers, because a task held its thread for 6.1 to 6.2 ms
- Old: | small-amount rule (stand-in) |
  New: | small-amount rule |
  Lesson: cap1-03
- Old: Size pools and queues with Little's law, then check the limit of whatever sits behind them.
  New: Size pools and queues with Little's law and a measured time, then check the limit of whatever sits behind them.
  Lesson: cap1-02
- Old: JSON dumps carry `state` and `virtual` from JDK 25;
  New: on JDK 25, JSON dumps carry `state` and `virtual`;
  Lesson: cap1-03: the dump is from JDK 25 only
- Old: The ledger pool is sized by Little's law (8 threads, 80 slots), bounded and named,
  New: The ledger pool is sized by Little's law from a measured time, bounded and named,
  Lesson: cap1-02
- Old: is pool-induced deadlock: cooks waiting for tickets behind them on the rail.
  New: is pool-induced deadlock: each task waits for a task behind it in the queue.
  Lesson: cap1-02
- Old: `Thread.print` lists platform threads (plus virtual threads on a carrier, from JDK 24).
  New: `Thread.print` lists platform threads: on the test Mac, 33 threads and no request.
  Lesson: cap1-03: the statement about JDK 24 is gone

## exec

- Old: | cooks waiting for tickets behind them |
  New: | bill tasks that wait for tasks behind them in the queue |
  Lesson: exec-09

## rx

- Old: and a packer at the end sends slips back saying how many more she can take.
  New: and a packer at the end sends requests back that say how many more she can take.
  Lesson: rx-01: the slip is gone, the picture is a note on the door with "two loaves, then wait for my next note"
- Old: also comes in Kotlin, with Kotlin `Flow` and coroutine counterparts where they exist.
  New: also comes in Kotlin.
  Lesson: rx-02, rx-05, rx-06, rx-08: the coroutine code is out, because no run checked it
- Old: | the oven hands the packer a pad of slips |
  New: | the customer can now write notes to the bakery |
  Lesson: rx-01: the slip is gone, the picture is a note on the door with "two loaves, then wait for my next note"
- Old: | the packer's slip: "send me n more" |
  New: | the note on the door: "two loaves, then wait for my next note" |
  Lesson: rx-01: the slip is gone, the picture is a note on the door with "two loaves, then wait for my next note"
- Old: On the bakery line, that's the packer's slip.
  New: At the bakery, that is the note on the door.
  Lesson: rx-01: the slip is gone, the picture is a note on the door with "two loaves, then wait for my next note"
- Old: | the slicer, the inspector |
  New: | the slicer |
  Lesson: rx-03: the inspector is gone
- Old: | the customer who changes their mind |
  New: | the search box: a new letter cancels the old search |
  Lesson: rx-03: SwitchMapDemo
- Old: // 4 attempts: 0, 100, 300, 700 ms
  New: // 4 attempts; jitter changes the waits of 100, 200, 400 ms
  Lesson: rx-05: with the default jitter, the measured waits were far from the round numbers
- Old: | a small pile, and an alarm when it overflows |
  New: | a small pile, and the belt stops when the pile is full |
  Lesson: rx-07
- Old: | a show that repeats its last announcement |
  New: | a show that repeats its last message |
  Lesson: rx-08
- Old: Picture it: `StepVerifier` is a quality inspector with a script, and a clock she can wind forward.
  New: `StepVerifier` checks each signal against a script, and virtual time moves the clock.
  Lesson: rx-08: the picture of the inspector is gone
- Old: `TestPublisher` drives a source by hand; `PublisherProbe` proves a branch ran. `checkpoint("name")` labels errors cheaply, `log()` prints every signal, `Hooks.onOperatorDebug()` is a costly last resort.
  New: `TestPublisher` drives a source by hand; `PublisherProbe` proves a branch ran. `checkpoint("name")` adds a name to an error, and `log()` prints every signal.
  Lesson: rx-08: Hooks.onOperatorDebug() is out of the lesson

## co

- Old: | start the potatoes and get on |
  New: | set the table and get on |
  Lesson: co-02: the demo starts `setTable()`
- Old: | with virtual threads, a cheap helper at every pot |
  New: | |
  Lesson: co-04, co-11: no lesson has this picture
- Old: Look the dispatcher up with `ContinuationInterceptor` (1.11).
  New: Look the dispatcher up with `ContinuationInterceptor`.
  Lesson: co-04: the old key is not deprecated in 1.11, it needs an opt-in
- Old: or `while (isActive)` every few hundred items
  New: or `while (isActive)`, for example one time for each 1,000 items
  Lesson: co-05
- Old: | root `launch` (in a scope you created, or a supervisor's child) |
  New: | `launch` whose failure no parent takes (in a scope with a `SupervisorJob`, or in `supervisorScope`) |
  Lesson: co-06: the lesson does not use the words "root coroutine"
- Old: | root `async` | kept in the `Deferred`; `await()` rethrows it |
  New: | `async` under a supervisor | kept in the `Deferred`; `await()` rethrows it |
  Lesson: co-06
- Old: Handlers only work on roots. Put
  New: A handler gets a failure only when no parent takes it. Put
  Lesson: co-06
- Old: handlers only work on roots.
  New: a handler gets a failure only when no parent takes it.
  Lesson: co-06
- Old: | wait for the neighbour's ticket without standing at her door |
  New: | wait for the neighbour's pie without standing at her fence |
  Lesson: co-11
- Old: | a recipe card for the conveyor kitchen |
  New: | each subscriber cooks the dish again |
  Lesson: co-11: the conveyor kitchen is gone
- Old: Virtual threads (a cheap helper at every pot) for
  New: Virtual threads for
  Lesson: co-11
- Old: Reactor (a line of stations) where
  New: Reactor where
  Lesson: co-11

## flow

- Old: the wall with a hatch and a shelf that `flowOn` and `buffer` build, and the overflow policies that decide which plate is lost when the shelf is full.
  New: the wall with a hatch that `flowOn` builds, the belt that `buffer` builds, and the overflow policies that decide which value is lost when the belt is full.
  Lesson: flow-04: the picture is now a belt with places
- Old: You string a net under the cook with `catch`, cook again with `retry`, and set an egg timer with `timeout`.
  New: You send crackers from the pass with `catch`, cook again with `retry`, and set a limit for the wait with `timeout`.
  Lesson: flow-06: the picture is now the pass with a plate of crackers
- Old: to Reactor, and to a rehearsal on a fake clock.
  New: to Reactor, and to tests on a virtual clock.
  Lesson: flow-08: no rehearsal dinner
- Old: | a signed "no more, thanks" note |
  New: | the diner who wants no more food |
  Lesson: flow-02
- Old: | a wall with a hatch and a 64-spot shelf, and a second cook behind it |
  New: | a wall with a hatch and a 64-spot shelf, and a reader in the back room |
  Lesson: flow-03
- Old: | a shelf with n spots; a shelf with one spot; shelves that snap together |
  New: | a belt with n places; a belt with one place; two belts that become one |
  Lesson: flow-04: the picture is now a belt with places
- Old: | a zipper; a slate with one line per source |
  New: | a zipper; the oven door screen with the newest reading and target |
  Lesson: flow-05: the slate is gone
- Old: | a net under the cook's side of the line | `catch` |
  New: | the pass, which sends crackers when the kitchen fails | `catch` |
  Lesson: flow-06: the picture is now the pass with a plate of crackers
- Old: | the note left at one spot when the line stops |
  New: | the desk at the door, which hears how the dinner ended |
  Lesson: flow-06
- Old: | the egg timer | `timeout` |
  New: | the cook who does not wait longer for the bakery | `timeout` |
  Lesson: flow-06: the egg timer is gone
- Old: | the neighbour's line of stations, each asking for n items | Reactor and `request(n)` | 8 |
  New: (line removed)
  Lesson: flow-08: no lesson of the track has this picture
- Old: | a rehearsal dinner on a fake clock, and its note-taker |
  New: | a dinner on a virtual clock, and a writer who never misses a word |
  Lesson: flow-08
- Old: | same context | `emit` from another context (`withContext`, a launched child) | "Flow invariant is violated" | same kitchen, same cook? | / | exception transparency | `emit` again after the downstream threw | "Flow exception transparency is violated" | was the last plate sent back? |
  New: | exception transparency | `emit` again after the downstream threw | "Flow exception transparency is violated" | was the last plate sent back? | / | same context | `emit` from another context (`withContext`, a launched child) | "Flow invariant is violated" | same kitchen, same cook? |
  Lesson: flow-02: the source checks an earlier failure before the context
- Old: | a shelf with n spots; a full shelf makes the cook wait |
  New: | a belt with n places; a full belt makes the cook wait |
  Lesson: flow-04: the picture is now a belt with places
- Old: | the hatch's usual shelf |
  New: | a belt with the usual 64 places |
  Lesson: flow-04: the picture is now a belt with places
- Old: | a shelf with one spot |
  New: | a belt with one place |
  Lesson: flow-04: the picture is now a belt with places
- Old: | the table changed its mind: bin the old dish |
  New: | only the newest order stays on the stove |
  Lesson: flow-05
- Old: | a slate with one line per source |
  New: | the oven door screen: newest reading, newest target |
  Lesson: flow-05
- Old: | two queues, one door |
  New: | orders from the table and by phone |
  Lesson: flow-05
- Old: `DEFAULT_CONCURRENCY`, `debounce`, `sample` and `timeout` are `@FlowPreview`
  New: `DEFAULT_CONCURRENCY` and `timeout` are `@FlowPreview`
  Lesson: flow-05, flow-06: no lesson has `debounce` or `sample`
- Old: | a net under the cook's side |
  New: | the pass sends crackers when the kitchen fails |
  Lesson: flow-06: the picture is now the pass with a plate of crackers
- Old: | work the net should cover |
  New: | work that `catch` must cover |
  Lesson: flow-06: the picture is now the pass with a plate of crackers
- Old: | hang it above the net |
  New: | |
  Lesson: flow-06: the picture is now the pass with a plate of crackers
- Old: | the note left when the line stops |
  New: | the desk at the door hears how it ended |
  Lesson: flow-06
- Old: | the egg timer |
  New: | the cook does not wait longer for the bakery |
  Lesson: flow-06
- Old: | the cook waits, chalk raised |
  New: | the cook waits for the slowest listener |
  Lesson: flow-07
- Old: | never chalked up, or chalked over the slow reader's line |
  New: | never on the slate, or written over the slow reader's line |
  Lesson: flow-07
- Old: Picture Reactor as the neighbour's line of stations, where each station asks the one before it for n items. A Flow asks nothing; it suspends.
  New: A Reactor subscriber asks for n items. A Flow asks nothing; it suspends.
  Lesson: flow-08
- Old: | `conflate()` | `onBackpressureLatest()` | |
  New: | `conflate()` | `onBackpressureLatest()` | a `concatMap` after it needs a prefetch of 0, or it keeps a stale value |
  Lesson: flow-04: with a prefetch of 1, Reactor showed all 3 readings
- Old: Picture `runTest` as a rehearsal dinner on a fake clock, and Turbine as its note-taker, who writes down every plate the instant it is served.
  New: `runTest` gives a test a virtual clock. Picture Turbine as a writer who never misses a word.
  Lesson: flow-08
- Old: An unread event fails the test, and the timeout is 3 s of real time.
  New: An unread event fails the test, and the timeout runs on the real clock.
  Lesson: flow-08: the 3 s has no run
- Old: exception transparency. The library's own operators skip
  New: the same context ("Flow invariant is violated"). The library's own operators skip
  Lesson: flow-02: the order of the checks
- Old: cancellation, the same context ("Flow invariant is violated") and the same context
  New: cancellation, an earlier failure ("Flow exception transparency is violated") and the same context
  Lesson: flow-02

## io

- Old: a clerk who owns a row of boxes, an in-tray for notes from other threads, a line of stations, and a clerk who never stops to make a phone call
  New: a clerk who keeps a row of boxes, a line of stations, and a clerk who never stops for a phone call
  Lesson: io-03: no in-tray in the lesson
- Old: the page count on the envelope; trays from a shared stack; the night inspector; a full out-tray with two painted marks
  New: the page count on the envelope; trays from one stack that go back when the letter is done; the full tray of a slow customer
  Lesson: io-04: the inspector and the painted marks are gone
- Old: | a rule book that reads only the label on each job: counter clerk, back office or temporary helper |
  New: | a rule board that reads only the label on each job: counter clerk, back office or temporary helper |
  Lesson: io-06
- Old: | the loading dock that skips the counter; a board of lit boxes; a drop box for a whole list of jobs; the JDK's own light-watcher |
  New: | the loading dock that skips the counter |
  Lesson: io-08: only the loading dock is in the lesson
- Old: | virtual-thread pollers on Linux from 22; `synchronized` no longer pins from 24 (JEP 491) |
  New: | `synchronized` no longer pins from 24 (JEP 491) |
  Lesson: io-08: no version for the pollers, the lesson has read JDK 25 only
- Old: the core `Handler` API is asynchronous; Servlet lives in the `ee8` to `ee11` environments
  New: the core `Handler` API is asynchronous
  Lesson: io-07: the Servlet environments are out of the lesson
- Old: SIMPLE samples about 1 in 128 buffers; use PARANOID in tests
  New: SIMPLE has a sampling interval of 128; use PARANOID in tests
  Lesson: io-04
- Old: | checks every 1 s; warns past 2 s; stack trace past 5 s |
  New: | checks every 1 s; warns after 2 s of one task; stack trace after 5 s |
  Lesson: io-05
- Old: warning and stack trace at 2 s |
  New: check every 2 s; the first warning has the stack trace; on the test Mac, a block of 3 s gave no warning |
  Lesson: io-06
- Old: | `maxThreads` 200, `maxConnections` 8192, `acceptCount` 100 |
  New: | `maxThreads` 200, `maxConnections` 8192 |
  Lesson: io-01: `acceptCount` is not in the lesson
- Old: | JDK poller on Linux | JDK 21: `Read-Poller` / `Write-Poller` platform threads; JDK 22+: `MasterPoller` + one virtual read sub-poller per core (power of 2, at most 32) |
  New: | JDK 25 poller | on the test Mac: `Read-Poller` and `Write-Poller`, platform threads; on Linux (from the source): `MasterPoller` with virtual sub-pollers |
  Lesson: io-08
- Old: Backpressure: in `channelReadComplete`, `if (!isWritable) autoRead = false`;
  New: Backpressure: in `channelRead`, after each message, `if (!isWritable) autoRead = false`;
  Lesson: io-04: with the check in `channelReadComplete`, 721,380 to 1,050,112 bytes were in the queue; with the check after each read, 100,640 to 111,920
- Old: | the rule book that argues with itself |
  New: | the rule board that argues with itself |
  Lesson: io-06
- Old: No zero-copy when the JVM must change the bytes (TLS in the JVM, compression).
  New: No zero-copy when the program must change the bytes, for example to compress them.
  Lesson: io-08: no source or run for TLS
- Old: non-blocking read + JDK `Poller` (epoll one-shot) + park.
  New: non-blocking read + JDK `Poller` (epoll or kqueue) + park.
  Lesson: io-08
- Old: On JDK 21, what happens when a virtual thread calls
  New: On JDK 25, what happens when a virtual thread calls
  Lesson: io-08: the runs and the source are JDK 25
- Old: `NioSocketImpl` keeps the socket non-blocking, gets EAGAIN, registers the file descriptor with the `Poller` (epoll, one-shot) and parks. On JDK 21 the pollers are platform threads such as `Read-Poller`; from JDK 22 on Linux, one platform `MasterPoller` drives virtual sub-pollers.
  New: `NioSocketImpl` finds no data, registers the socket with the `Poller` and parks. On the test Mac, one `Read-Poller` thread waited for 2,000 sockets. On Linux, one platform thread `MasterPoller` has sub-pollers that are virtual threads.
  Lesson: io-08
- Old: and io_uring was not faster in this track's runs.
  New: and this track has no measurement of io_uring.
  Lesson: io-08: io_uring was not run

## gen

- Old: a box signed "fruit only", a crate of apples
  New: a door with the sign "fruit only", a crate of apples
  Lesson: gen-02: the sign is on the door of the storeroom, and not on a box
- Old: | a box signed "fruit only" |
  New: | a door with the sign "fruit only" |
  Lesson: gen-02: the sign is on the door of the storeroom, and not on a box
- Old: | two signs on one box |
  New: | two signs on one door |
  Lesson: gen-02: the sign is on the door of the storeroom, and not on a box
- Old: the caller's type must satisfy both: two signs on one box.
  New: the caller's type must satisfy both: two signs on one door.
  Lesson: gen-02: the sign is on the door of the storeroom, and not on a box
- Old: `protected` and `internal` are checked.
  New: `protected` members are checked.
  Lesson: gen-04: only the `protected` case has a run
- Old: and a super type token is that label carved into a shelf's frame, where erasure can't reach.
  New: and a super type token keeps the whole label in the declaration of a subclass, where erasure can't reach.
  Lesson: gen-09: the carved shelf is gone
- Old: | a problem slip that fits any order |
  New: | a delivery note that gives a problem or a good value |
  Lesson: gen-11
- Old: | one bell per kind of delivery, a doorman at each |
  New: | a board of bells, and a door with a check in front of each narrow listener |
  Lesson: gen-11
- Old: | a card tab that names its slot and what goes in it |
  New: | a label on a drawer: the name of the fact, and its type |
  Lesson: gen-11

## fp

- Old: a second cook who checks the clock, trusts a scale left on ounces and eats batter
  New: a second cook who looks at the clock and eats a spoon of batter
  Lesson: fp-01: the scale is gone
- Old: a card with a note pinned on: one shared box, not a copy
  New: a card that points at a note on the wall: one shared note, not a copy
  Lesson: fp-02
- Old: cookie trays: each step finishes the whole tray first
  New: a plate of cookies: each helper finishes the full plate first
  Lesson: fp-05
- Old: the same line in a disposable piping bag: squeeze it once
  New: the same line, but it works only one time
  Lesson: fp-05: a stream fails at the second read
- Old: five small kitchen habits, each with one job
  New: two cooks with one dish: the first brings the dish back, the second brings an answer
  Lesson: fp-06
- Old: a note saying what went wrong, instead of a pan thrown across the room
  New: a note saying what went wrong, instead of a bowl thrown across the room
  Lesson: fp-07
- Old: a note that leaves by the side door and skips to the end of the line
  New: a note that goes past the oven, to the end of the line
  Lesson: fp-07
- Old: a shop window: you can't touch the cakes, the baker can
  New: a menu board on the wall: you read it, and the planner writes on it
  Lesson: fp-08
- Old: a printed recipe nobody edits; new editions instead of crossings-out
  New: a printed page with the menu: a change is a new page
  Lesson: fp-08
- Old: | Picture it | a whole tray per step | one cookie down the whole line | the same line, single use |
  New: | Picture it | the full plate for each step | one cookie down the whole line | the same line, single use |
  Lesson: fp-05
- Old: | `apply` | set up a new tray |
  New: | `apply` | the first cook: the dish comes back |
  Lesson: fp-06
- Old: | `also` | note it in passing |
  New: | `also` | the first cook: the dish comes back |
  Lesson: fp-06
- Old: | `let` | taste with a spoon |
  New: | `let` | the second cook: an answer comes back |
  Lesson: fp-06
- Old: | `run` | read the oven's own dials |
  New: | `run` | the second cook: an answer comes back |
  Lesson: fp-06
- Old: | `with(x)` | read off the card in your hand |
  New: | `with(x)` | the second cook: an answer comes back |
  Lesson: fp-06
- Old: the pan thrown across the room, kept for real accidents
  New: the bowl thrown across the room, kept for real accidents
  Lesson: fp-07
- Old: | catch the pan at the door |
  New: | catch the bowl, and write a note |
  Lesson: fp-07
- Old: `adding`, `addingAll`, `removingAt`, `replacingAt`, `putting` return new versions that share structure
  New: `adding` and `addingAll` return new versions that share structure
  Lesson: fp-08: the other names have no support
- Old: the old `add`/`put` names are deprecated
  New: the old name `add` is deprecated
  Lesson: fp-08: the compiler message is for `add`

## pat

- Old: the town hall for Singleton
  New: a price list in a room with one door for Singleton
  Lesson: pat-01
- Old: the "ring me when the bread arrives" sheet for Observer
  New: the bell on the counter for Observer
  Lesson: pat-08
- Old: the town hall: one, and everyone knows where it is
  New: one price list in a room with one door: the first clerk writes it, the others read it
  Lesson: pat-01
- Old: `PUBLICATION` may run the initializer twice
  New: `PUBLICATION` may run the initializer in each thread (8 times with 8 threads on the test Mac)
  Lesson: pat-01
- Old: the furniture maker's matching table and chairs
  New: one courier, and all its services match
  Lesson: pat-02: the furniture maker is gone; the set is for one courier
- Old: the sandwich counter: add parts as you go, checked at the end
  New: a helper that collects the values, and then makes the finished object
  Lesson: pat-03: the sandwich counter is gone
- Old: the sign shop's single A stencil
  New: one box in the shop, and each order slip points at it
  Lesson: pat-06
- Old: choosing a courier: cheapest, fastest, or the van in the rain
  New: choosing a courier: today the cheapest, today the fastest
  Lesson: pat-07: no rain rule
- Old: the "ring me when the bread arrives" sheet |
  New: a bell on the counter: one ring, and each person who listens hears it |
  Lesson: pat-08
- Old: order slips on a spike, done, undone, done again
  New: paper slips on a metal pin: take the top one, and do the opposite
  Lesson: pat-08
- Old: many people reading the price board, one person changing it
  New: many can read the price list, one person can change it
  Lesson: pat-11: no price board
- Old: a fresh helper for every order
  New: a new virtual thread for each order
  Lesson: pat-11: no picture in the lesson
- Old: Resilience4j 2.4.0
  New: Resilience4j
  Lesson: pat-11: the source has no version
- Old: or libraries that hand you one, such as annotation processing or tools that read compiled classes
  New: or libraries that hand you one, such as annotation processing
  Lesson: pat-10: the class-reading tools are gone
- Old: as in Java's annotation processing API or the ASM library
  New: as in Java's annotation processing API
  Lesson: pat-10: ASM is gone

## dop

- Old: | Records (JEP 395) |
  New: | Records |
  Lesson: dop-01 has no JEP number
- Old: | Sealed classes and interfaces (JEP 409) |
  New: | Sealed classes and interfaces |
  Lesson: dop-02: the JEP numbers were removed
- Old: | `instanceof` patterns (JEP 394) |
  New: | `instanceof` patterns |
  Lesson: dop-03: the JEP numbers were removed
- Old: guards (JEP 441) |
  New: guards |
  Lesson: dop-03
- Old: | Record patterns (JEP 440) |
  New: | Record patterns |
  Lesson: dop-03
- Old: | preview in every JDK from 23 to 27, still preview |
  New: | preview in JDK 25 |
  Lesson: dop-03: the range of JDKs was removed
- Old: | Candidate JEP, on hold, in no JDK |
  New: | a proposal, "on hold" in January 2026; a syntax error in `javac` 25 |
  Lesson: dop-01
- Old: | a form printed straight onto the page, with no envelope |
  New: | the data is in the slot, and not a reference to it |
  Lesson: dop-04: the picture is gone
- Old: And with value objects, the JVM, not you, decides what gets printed onto the page, and only small forms qualify.
  New: And with value objects, the JVM, not you, decides what is flat, and only small values qualify.
  Lesson: dop-04
- Old: Even there, flattened values must be read atomically and allow null, so values with 64 bits or more of field data aren't normally flattened.
  New: Even there, a value with 64 bits or more of data cannot normally be flat.
  Lesson: dop-04: the reason has no support

## kt

- Old: Not functions without lambdas: `expected performance
  New: Not functions without lambdas: `Expected performance
  Lesson: kt-01: the messages of Kotlin 2.4.21 start with a capital letter
- Old: makes the compiler warn `expected performance
  New: makes the compiler warn `Expected performance
  Lesson: kt-01: the messages of Kotlin 2.4.21 start with a capital letter
- Old: `illegal usage of inline parameter`
  New: `Illegal usage of inline parameter`
  Lesson: kt-01: the messages of Kotlin 2.4.21 start with a capital letter
- Old: `value class must have exactly one
  New: `Value class must have exactly one
  Lesson: kt-02: the messages of Kotlin 2.4.21 start with a capital letter
- Old: `multiple potential context arguments`
  New: `Multiple potential context arguments`
  Lesson: kt-05: the messages of Kotlin 2.4.21 start with a capital letter
- Old: `no context argument for
  New: `No context argument for
  Lesson: kt-05: the messages of Kotlin 2.4.21 start with a capital letter
- Old: pigeonholes that only take envelopes box it
  New: the shared shelf that takes only envelopes boxes it
  Lesson: kt-02
- Old: (`SynchronizedLazyImpl` by default) plus an initializer lambda
  New: (with a lock by default) plus an initializer lambda
  Lesson: kt-03: the class name is not in the lessons
- Old: two objects per instance, read through `Lazy.getValue()`; exceptions are not kept
  New: a page with `by lazy` took 64 bytes on the test Mac before the first read, and a page with a getter 16; exceptions are not kept
  Lesson: kt-03: measured
- Old: The constructor stores a new `SynchronizedLazyImpl` (and the lambda it holds)
  New: The constructor stores a new `Lazy` object (and the lambda it holds)
  Lesson: kt-03
- Old: plus `ExperimentalExtendedContracts` for `returnsNotNull()`, `holdsIn`
  New: plus `ExperimentalExtendedContracts` for `returnsNotNull()`
  Lesson: kt-05: `holdsIn` was removed

## mem

- Old: The JDK 26 and 27 details come from reading the JDK source, and the lessons say so.
  New: Some details of JDK 24, 26 and 27 come from the JDK source and not from a run, and the lessons say so.
  Lesson: mem-05, mem-06: the flags ran with JDK 27.0.1
- Old: a worker's desk and notepad
  New: a worker's desk, with a list of shelf numbers
  Lesson: mem-01
- Old: the back room with the plans for every kind of box
  New: the filing room with the plan of each kind of box
  Lesson: mem-01
- Old: a stretch of shelf each worker reserves for their own new boxes
  New: each worker's own table for new boxes
  Lesson: mem-02
- Old: the new-arrivals shelves / long-term storage
  New: the tables for new boxes near the door / the long-term storage at the back
  Lesson: mem-04
- Old: | ticking that stretch of shelf on the floor plan |
  New: | a small note at each store, so the crew reads only the marked parts of the storage |
  Lesson: mem-04: the floor plan is gone
- Old: a crew with a stopwatch that splits the floor into equal bays and clears the messiest first
  New: a crew that paints lines on the floor, and cleans the worst areas first
  Lesson: mem-04: no stopwatch
- Old: a crew that moves boxes while the workers keep working, leaving forwarding notes
  New: a crew that moves boxes while the workers work, and writes each new shelf number in a small book
  Lesson: mem-05
- Old: | Epsilon | a crew that never shows up |
  New: | Epsilon | no cleaning at all: the floor is a budget |
  Lesson: mem-05: no crew in the text
- Old: a box nobody needs, still on a note
  New: a box nobody needs, still on the list at the door
  Lesson: mem-07
- Old: a photo of every shelf, for detectives
  New: a photo of the full floor, with each note to each box
  Lesson: mem-07
- Old: a corner of the yard rented with a return date
  New: a part of the yard that becomes free when you close it
  Lesson: mem-07
- Old: give off-heap memory a return date with a confined FFM arena
  New: free off-heap memory at a known moment with a confined FFM arena
  Lesson: mem-07
- Old: Off-heap memory with a return date:
  New: Off-heap memory that you free yourself:
  Lesson: mem-07
- Old: | G1 | the crew with a stopwatch |
  New: | G1 | equal areas, the worst first |
  Lesson: mem-04
- Old: | Epsilon | the crew that never shows up |
  New: | Epsilon | nobody cleans |
  Lesson: mem-05
- Old: | same | same | same | / | Generational Shenandoah
  New: | same | same | the only mode; `-XX:+ZGenerational` stops the JVM | / | Generational Shenandoah
  Lesson: mem-05: run with JDK 27.0.1
- Old: | `InitialRAMPercentage` | 1.5625 | 1.5625 | 1.5625 | 0 | 0 |
  New: | `InitialRAMPercentage` | 1.5625 | 1.5625 | 1.5625 | not checked | 0 |
  Lesson: mem-06: the JDK 26 claim was removed
- Old: | `MaxRAM` | works | works | works | deprecated | obsolete |
  New: | `MaxRAM` | works | works | works | not checked | ignored, with a warning |
  Lesson: mem-06: the JDK 26 claim was removed
- Old: | deprecated for removal since JDK 18; `--finalization=disabled` turns it off |
  New: | deprecated for removal; `--finalization=disabled` turns it off |
  Lesson: mem-03: the JDK 18 claim was removed
- Old: The JDK 26 and 27 rows come from the JDK source, not from runs.
  New: The columns for JDK 24 and 26, and the compact headers of JDK 27, come from the JDK source. The other facts of JDK 27 come from runs with 27.0.1.
  Lesson: mem-01, mem-05, mem-06
- Old: and the floor of the young pauses' after-values. A full GC's after-value is the live set.
  New: and the low points of the after-values, which come after the mixed collections. One young pause says little. A full GC's after-value is the live set.
  Lesson: mem-06: the number after a young pause is not the live set, so look at the low points
- Old: | CPU, allocation stalls, 8-byte references |
  New: | allocation stalls, processor time beside your program, 8-byte references |
  Lesson: mem-05: on 12 cores, G1 and Parallel used more CPU than ZGC
- Old: | the same goals as ZGC, if your JDK includes it | availability |
  New: | the same goals as ZGC, with 4-byte references | a JDK build that does not have it |
  Lesson: mem-05
- Old: Rising floor in the GC log:
  New: Low points that go up and up in the GC log:
  Lesson: mem-06: the number after a young pause is not the live set, so look at the low points
- Old: Flat floor but a growing process:
  New: Flat low points but a growing process:
  Lesson: mem-06: the number after a young pause is not the live set, so look at the low points
- Old: a JDK 25 process with `-Xmx256m` committed 388 MB
  New: a JDK 25 process with `-Xmx256m` committed 417 MB on the test Mac
  Lesson: mem-01: new run
- Old: It pays in CPU, headroom and 8-byte references; Shenandoah makes the same trade with another design.
  New: It pays in free heap, processor time beside your program and 8-byte references; Shenandoah also has short pauses, and keeps 4-byte references.
  Lesson: mem-05
- Old: the floor of the young pauses and a full GC's after-value show the live set
  New: the low points after the mixed collections are near the live set, and a full GC's after-value is the live set
  Lesson: mem-06: the number after a young pause is not the live set, so look at the low points
- Old: On JOL's numbers the same objects grow by about a fifth, which eats most of the extra 6 GB.
  New: On the test Mac, a list of 1,000 `Integer` objects grew by 24%, so growth like that takes all of the extra 6 GB.
  Lesson: mem-01: 24% was measured
- Old: Young pauses end at 300, 340, 385, 430 and 470 MB over an hour, and a full GC goes
  New: The low points of the heap after the mixed collections are 300, 340, 385, 430 and 470 MB over an hour, and a full GC goes
  Lesson: mem-06: the number after a young pause is not the live set, so look at the low points
- Old: A rising floor and a full GC that frees little mean
  New: Low points that rise and a full GC that frees little mean
  Lesson: mem-06: the number after a young pause is not the live set, so look at the low points
- Old: with a flat floor. Changing collectors
  New: with flat low points. Changing collectors
  Lesson: mem-06: the number after a young pause is not the live set, so look at the low points

## mem

- Old: so growth like that takes all of the extra 6 GB.
  New: so bigger objects can take most or all of the extra 6 GB.
  Lesson: mem-01, and the marked answer says "most"
- Old: 470 MB over an hour, and a full GC goes
  New: 470 MB over an hour. Some hours later, a full GC goes
  Lesson: mem-06: the two numbers must fit together

## cap2

- Old: the in-tray, and the full out-tray with two painted marks
  New: and the customer who does not pick up the replies
  Lesson: cap2-01, io-03, io-04: the in-tray and the painted marks are gone
- Old: the bakery's slip "send me 10 more" from the Reactive track, the shelf in the hatch from Kotlin Flow in depth,
  New: the bakery's note "two loaves, then wait for my next note" from the Reactive track, the full belt from Kotlin Flow in depth,
  Lesson: rx-01, flow-04: the slip and the shelf are gone
- Old: | the clerk's in-tray | the same lesson |
  New: | the clerk who gives each question a number, and calls it when the price comes in | the same lesson |
  Lesson: cap2-01
- Old: | the full out-tray with two painted marks |
  New: | the tray of a customer who collects the replies slowly |
  Lesson: io-04
- Old: | the packer's slip, "send me 10 more" |
  New: | the note on the bakery's door: "two loaves, then wait for my next note" |
  Lesson: rx-01
- Old: | the broken oven, baked again |
  New: | the clerk who asks again, if the question costs nothing |
  Lesson: cap2-03: no oven
- Old: | the shelf in the hatch: wait, or bin a dumpling |
  New: | the full belt: wait, or lose a dumpling |
  Lesson: flow-04: the belt
- Old: | a ticket stub matched to its coat |
  New: | the clerk gives each question a number |
  Lesson: cap2-01
- Old: | the note goes into the clerk's in-tray |
  New: | the same clerk writes each answer |
  Lesson: cap2-01
- Old: | the slip "send me 10 more", and the out-tray's two painted marks |
  New: | a customer who does not pick up the answers gets no new question |
  Lesson: cap2-01
- Old: | the oven baked again, but not by every packer in the same second |
  New: | ask one more time only if the question costs nothing |
  Lesson: cap2-03
- Old: after about p95, with its own permit
  New: after the usual time of a call, with its own permit
  Lesson: cap2-03: no p95
- Old: | text a second branch of the same shop |
  New: | call the second phone line of the courier |
  Lesson: cap2-03
- Old: | the full shelf: a loud bin, not a waiting cook |
  New: | the sign at the door says "full" |
  Lesson: cap2-03
- Old: `join()`: 1,163 ms, one price at a time; future handed back: 146 ms, ten at once (one run on a busy machine)
  New: `join()`: 1,112 ms, one price at a time; future handed back: 112 ms, ten at once (on the test Mac)
  Lesson: cap2-01: new runs
- Old: no policy: about 2 MB of replies queued (it varies); auto-read rule: 716,915 bytes; plus `FlowControlHandler`: 67,584
  New: no policy: 2,512,460 bytes of replies queued; auto-read rule: 659,638 bytes; plus `FlowControlHandler`: 67,584 (on the test Mac)
  Lesson: cap2-01: new runs
- Old: the service lives on Netty, Vert.x or Quarkus; connections in the hundreds of thousands; you need auto-read, decoders and flow control;
  New: the service already uses Netty; you need control of the protocol: auto-read, decoders and flow control;
  Lesson: cap2-03: Vert.x, Quarkus and the number have no support
- Old: the packer's slip at the network's level: read
  New: the customer's note at the network's level: read
  Lesson: rx-01
- Old: Hedging after about p95 costs about 5% more calls, not double.
  New: A hedge after 80 ms cost 5% more calls in the demo, not double.
  Lesson: cap2-03: 210 calls in place of 200
- Old: When it already runs on Netty or Vert.x, connections number in the hundreds of thousands, or the courier clients are non-blocking and a cancel must reach them
  New: When it already runs on Netty, you need control of the protocol, or the courier clients are non-blocking and a cancel must reach them
  Lesson: cap2-03
- Old: The event loop pays off for huge numbers of connections, control over the protocol and non-blocking clients.
  New: The event loop pays off for a service on Netty, control over the protocol and non-blocking clients.
  Lesson: cap2-03

## cap3

- Old: | order slips on a spike, and a note that something happened |
  New: | a bell on the counter: something happened, and each listener hears it |
  Lesson: pat-08: the spike is gone
- Old: | a printed recipe book: new editions, never crossings-out |
  New: | a printed page with the menu: a change is a new page |
  Lesson: fp-08
- Old: | a note saying what went wrong, not a thrown pan |
  New: | a note saying what went wrong, not a thrown bowl |
  Lesson: fp-07
- Old: | the board of delivery bells by the back door |
  New: | the board of bells, each with a label |
  Lesson: cap3-02
- Old: | the "ring me when the bread arrives" sheet |
  New: | the list of names at a bell: if one person falls, the clerk goes to the next name |
  Lesson: cap3-02: the sheet is gone
- Old: is set aside with its reason, and never retried.
  New: is set aside with its reason, and not sent again before the bug is repaired.
  Lesson: cap3-03: a tool sends refused scans again after the repair
- Old: The sign-up sheet's rules hold: return a handle
  New: Three rules hold for handlers: return a handle
  Lesson: cap3-02: the sheet is gone

## cap4

- Old: the costume department, the printing press)
  New: the costume department)
  Lesson: cls-06: no printing press
- Old: the warehouse of *Memory and garbage collection* (the box that never leaves the desk, the cleaning crew's notes)
  New: the warehouse of *Memory and garbage collection* (the notes that the cleaning crew follows)
  Lesson: mem-02: the box on the desk is gone
- Old: Lesson 3's demos start child JVMs and take ten to twenty seconds; its AOT cache commands need JDK 25.0.4 or later and say so.
  New: Lesson 3's benchmark and its start-up demo start child JVMs, and each takes about 20 seconds; use JDK 25.0.4 or later for the AOT cache.
  Lesson: cap4-03
- Old: the fair taste test in a warmed-up kitchen; the box that never leaves the desk
  New: the fair taste test in a warmed-up kitchen
  Lesson: mem-02
- Old: the running order written the afternoon before; one dress rehearsal per holder
  New: the sheet that the manager writes in the afternoon; one dress rehearsal per holder
  Lesson: cap4-03
- Old: yesterday's shelves in the back room, with notes; a pop-up stall that sells only what the factory packed
  New: yesterday's shelves in the back room, with notes; a shop in a van that sells only what the factory packed
  Lesson: boot-03
- Old: This app's numbers (JDK 21, busy machine)
  New: This app's numbers (JDK 25, test Mac)
  Lesson: cap4-03: new runs with JDK 25
- Old: Byte Buddy 64 to 160, JDK proxy 208
  New: Byte Buddy 160, JDK proxy 208
  Lesson: cap4-03: new runs with JDK 25
- Old: reflective 2,207, generated 991
  New: reflective 2,264, generated 1,021
  Lesson: cap4-03: new runs with JDK 25
- Old: 30 proxies, 3 Byte Buddy classes, 123 hidden
  New: 30 proxies, 3 Byte Buddy classes, 92 hidden
  Lesson: cap4-03: new runs with JDK 25
- Old: 13 `SingletonCell`, 1 `ByteArrayClassLoader`, 119 proxy objects
  New: 13 `SingletonCell`, 1 `ByteArrayClassLoader`, 116 proxy objects
  Lesson: cap4-03: new runs with JDK 25
- Old: | `jcmd <pid> GC.heap_dump file.hprof`, MAT path to GC roots | cell, map, container, `main`'s local |
  New: | `jcmd <pid> GC.heap_dump file.hprof`; or release the container and count again | container, cell, object, its class and its loader: all gone after the release |
  Lesson: cap4-03: the MAT path was removed
- Old: factory per prototype, identity checks in `get`, interceptors
  New: factory per prototype, interceptors
  Lesson: cap4-03: no identity checks
- Old: until restart if a constructor throws, and constructors with checked exceptions need wrapping.
  New: until restart if a constructor throws.
  Lesson: cap4-03: checked exceptions have no support
- Old: loaded 2,207 classes against 991 for generated wiring
  New: loaded 2,264 classes against 1,021 for generated wiring (JDK 25, test Mac)
  Lesson: cap4-03: new runs with JDK 25
- Old: On a shared machine, the time error was larger than most scores and the JDK proxy's time ranged from about 110 ns to over 3,000 across runs, while its bytes per call stayed at 208 to 213.
  New: On the test Mac, the JDK proxy's time ranged from 42 to 588 ns in nine runs, while its bytes per call were 208 in each run.
  Lesson: cap4-03: new runs with JDK 25
- Old: With a dynamic AppCDS archive on JDK 21, the reflective
  New: With an AppCDS archive on JDK 25, the reflective
  Lesson: cap4-03: new runs with JDK 25
- Old: At dump time JDK 21 skips each proxy class with `Unsupported location`
  New: In the training run, the JVM skips each proxy class with `Unsupported location`
  Lesson: cap4-03

## perf

- Old: read a flame graph from async-profiler without being fooled by it
  New: read a flame graph without being fooled by it
  Lesson: perf-06: JFR and FlameDemo make the graph
- Old: async-profiler is a separate download for lesson 6; this track used version 4.6.
  New: async-profiler (version 4.6 here) is a separate download, and lesson 6 does not need it: it makes its profiles with the JDK.
  Lesson: perf-06
- Old: | a quick cheat sheet, plus notes on every order |
  New: | a short note on the wall, plus notes on what the guests change |
  Lesson: perf-01
- Old: | switching technique halfway through a huge pot of soup |
  New: | a change to the new code in the middle of a loop |
  Lesson: perf-01: no picture in the lesson
- Old: | the apple corer: one gadget, one job, done in one push |
  New: | machine code that is ready in the JVM |
  Lesson: perf-02: the apple corer is gone
- Old: | the manager's glance through the door every few seconds |
  New: | the manager's look through the door every ten minutes |
  Lesson: perf-06
- Old: | about 200 calls (`Tier3InvocationThreshold`) |
  New: | 200 calls (`Tier3InvocationThreshold`); call 256 in the demo |
  Lesson: perf-01
- Old: | about 5,000 more calls (`Tier4InvocationThreshold`) |
  New: | 5,000 more calls (`Tier4InvocationThreshold`); call 5,376 in the demo for a method with one `if`, call 1,280 for a method with no branch and no call |
  Lesson: perf-01
- Old: Tier 1 is C1 for trivial methods;
  New: Tier 1 is C1 for very small methods, such as a getter (call 128 in the demo);
  Lesson: perf-01
- Old: JDK 27 can redact them.
  New: take them out with `jfr scrub` before you send the file. JDK 27 writes `[REDACTED]` for a variable with a name such as `STORE_PASSWORD`.
  Lesson: perf-05: no flag is necessary
- Old: ## async-profiler and flame graphs / ```bash
  New: ## Profiles and flame graphs / Begin with JFR: `FlameDemo` of lesson 6 draws a flame graph from its samples. Use async-profiler for more samples, or for the code of the JVM and the kernel. Its commands are from its documentation, and were not run on the test Mac: / ```bash
  Lesson: perf-06
- Old: # CPU (add -e ctimer if perf_events is blocked)
  New: # CPU (it changes to ctimer if Linux forbids the signal)
  Lesson: perf-06
- Old: Profilers built on `getStackTrace` suffer from safepoint bias; async-profiler doesn't.
  New: Profilers built on `getStackTrace` suffer from safepoint bias. JFR and async-profiler note the exact place; with JFR, a small bias stays.
  Lesson: perf-06
- Old: then C1 with profiling (about 200 calls) and C2 (about 5,000 more).
  New: then C1 with profiling (about 200 calls) and C2 (about 5,000 more, or earlier if the method has no branch and no call). A getter stays in C1.
  Lesson: perf-01
- Old: async-profiler samples stacks without safepoint bias, in cpu, wall, alloc and lock modes.
  New: A sampling profiler counts stacks. `getStackTrace()` has safepoint bias; JFR and async-profiler note the exact place. A CPU profile shows work, a wall profile also shows waits, and an allocation profile shows bytes.
  Lesson: perf-06
- Old: A profiler built on `Thread.getStackTrace()` charges 29% of the CPU to `String.split` itself, with nothing ever above it. async-profiler charges most of that time to methods `split` calls.
  New: Two profilers watch the same threads. In the samples inside `String.split`, one built on `Thread.getStackTrace()` has `split` itself at the top in 96%. JFR has it in 63%, and has `Arrays.copyOf`, which `split` calls, in 36%.
  Lesson: perf-06: BiasDemo on the test Mac
- Old: async-profiler skips small methods
  New: JFR skips small methods
  Lesson: perf-06
- Old: async-profiler interrupts the thread with a signal and walks the stack at the exact instruction, inlined frames included.
  New: JFR notes the exact place at the moment of the sample, so it finds `Arrays.copyOf`, which C2 copied into `split`.
  Lesson: perf-06
- Old: cpu=25.09ms
  New: cpu=29.67ms
  Lesson: perf-08

## cap5

- Old: ## Measured (lesson 3, seven cold starts each, a busy four-core machine)
  New: ## Measured (lesson 3, seven cold starts each, on the test Mac with 12 cores and much other work)
  Lesson: cap5-03
- Old: 17.6 to 32.1 ms | 46.3 to 71.9 ms
  New: 9 to 12 ms | 39 to 65 ms
  Lesson: cap5-03: three Kotlin runs and three Java runs
- Old: 139 to 181 ms | 192 to 256 ms
  New: 152 ms in one run | 198 ms in the same run
  Lesson: cap5-03: the record has this one run, and 25 to 47 ms as the difference in all runs
- Old: | 817 | 1,059 |
  New: | 838 | 1,031 |
  Lesson: cap5-03: Kotlin; Java has 836 and 1,030
- Old: | a few microseconds or less | a few microseconds or less |
  New: | 2 microseconds or less | 2 microseconds or less |
  Lesson: cap5-03
- Old: Times moved by a third between runs; the class counts didn't move.
  New: The generated component was 4 to 6 times as fast in each run, and the whole JVM run was 25 to 47 ms shorter. The times changed between runs: reflection needed 47 ms in one run and 65 ms in another. The class counts did not change.
  Lesson: cap5-03
- Old: three factories and the component redone, four factories restored from backup.
  New: three factories and the component written again, four factories not changed.
  Lesson: cap5-03: no backup in the lesson
- Old: and the build cache can skip KSP after an undo: make a fresh edit or add `--no-build-cache`.
  New: and after an undo the build cache gives the old output back (`FROM-CACHE`) without KSP's notes, so the next edit is a full run (100%). Make a new edit two times, or add `--no-build-cache`.
  Lesson: cap5-03
- Old: ## The real tools (November 2026)
  New: ## The real tools (their own pages, read on 15 December 2026)
  Lesson: cap5-03
- Old: also generates component implementations and factories; SPI plugins must move to the new Dagger SPI |
  New: also generates component implementations and factories; KSP cannot see the types that a kapt processor generates, so move those processors to KSP too |
  Lesson: cap5-03: the SPI warning is not in the lesson now
- Old: | `hilt-compiler` 2.60.1, built on Dagger for Android |
  New: | has its own KSP processor; built on Dagger |
  Lesson: cap5-03: no version in the lesson
- Old: | `kotlin-inject-compiler-ksp:0.9.0`, KSP only |
  New: | KSP is the way in its setup text |
  Lesson: cap5-03: no version in the lesson
- Old: | `koin-ksp-compiler` deprecated; the Koin Compiler Plugin (1.2.3) replaces it |
  New: | the KSP processor is deprecated; the Koin Compiler Plugin replaces it |
  Lesson: cap5-03: the version is not confirmed
- Old: `get()` still asks the container at run time |
  New: `get()` still asks the container at run time, but the plugin checks the graph in the build |
  Lesson: cap5-03
- Old: kotlinlang's KSP page still lists "Dagger: Alpha" and "Hilt: In progress"; trust dagger.dev.
  New: kotlinlang's KSP page of 23 November 2026 says that Dagger and Hilt support KSP officially.
  Lesson: cap5-03
- Old: wired the crew two to three times faster and loaded 817 classes against 1,059,
  New: wired the crew 4 to 6 times as fast on the test Mac and loaded 838 classes against 1,031,
  Lesson: cap5-03
- Old: ours moved by a third between runs.
  New: on the test Mac, reflection needed 47 ms in one run and 65 ms in another.
  Lesson: cap5-03
- Old: so 817 against 1,059 held in every run.
  New: so 838 against 1,031 held in every Kotlin run.
  Lesson: cap5-03
