# Concept videos for JVM Workbench

The owner's rule (learning-site skill, `video.md`, "The rules of the site"): this site already has short lesson videos
(Spotlight, and Manim on some lessons). No existing video changes. A story video goes only to a **concept lesson**: its
main idea is a mechanism, the idea has places or a path (something moves between parts), and a story explains it
better than code output alone. Builds, labs, tools, testing, set-up and choices keep their short videos only.

A concept video shows in two places: the "Concept videos" group at the top of the playlist page, and a "Concept video"
block on the lesson page after the lesson diagram. The list of lessons is `content/concept.json`; `site/build.py` reads it.

How a story is made: `brief/STORY.md`. The pilot, conc-01, is approved and live.

## Concept lessons (123)

| Lesson | Title | Story picture (first step) | The real thing (code panels) |
|---|---|---|---|
| conc-01 | Threads from zero | Your cinema needs one number tonight | Output of HelloThreads, SalesTotal.java, Java and Kotlin, Output of SalesTotal, ParallelSum, WaitingThreads, Output of T |
| conc-02 | A thread's life: start, join, sleep, interrupt | Friday evening, and Vera does not leave | Output of ThreadStates, jcmd <pid> Thread.print, Output of StopRequest, OutboxRelay.java (the bug), OutboxRelay.java (th |
| conc-03 | Race conditions: why count++ lies | Your shop closes, and the tally is too low | javap -c RaceDemo (the loop body), LostDepositDemo: one run, DoublePostingDemo.java, RaceDemo, fixed two ways, Measured  |
| conc-04 | synchronized and intrinsic locks | Carl must sign the total, and it is wrong | AuditDemo.java, Output of AuditDemo, javap -c AuditDemo (first block), Account.java, Output of ReentrancyDemo, Output of |
| conc-05 | wait, notify and guarded blocks | Breakfast in your hotel, and the rail is empty | Output of BusyWaitDemo, Kitchen.java, Output of IfInsteadOfWhile, Output of WokenThread, SignalFirst.java and its output |
| conc-06 | Deadlock, livelock and starvation | Two cars meet in the middle of the bridge | DeadlockDemo.java, Output of DeadlockDemo, In a terminal, jcmd <pid> Thread.print (cut), A health check, OrderedLocks.ja |
| conc-07 | Explicit locks: ReentrantLock, Condition, ReadWriteLock | Grace has the only key, and three readers wait | Output of TryLockDemo, Output of LeakedLock, Ledger.java, Rail.java, Output of WakeupCount, Rates.java, Output of Reader |
| conc-08 | Atomics and compare-and-set | Eight helpers collect coins on one board | Account.java, Output of OneStep (cut), MaxRace.java (version 1), MaxRace.java (version 2), Output of CasRetries, Output  |
| conc-09 | Concurrent collections | Your swimming club loses points, with no error | Output of MapShootout, Calls of ConcurrentHashMap, Output of SlowCompute (cut), The rate table, RecursiveUpdate.java, an |
| conc-10 | Synchronizers: latch, barrier, semaphore, phaser | Your museum opens when three rooms are ready | LatchDemo.java, and its output, MissedCountDown.java, and its output, MissedCountDown with -Pargs=finally, Output of Lat |
| conc-11 | Don't share: immutability, confinement, ThreadLocal | Your ski shop changes its prices today | SnapshotSwap, and its output, SnapshotSwap, the fix, FeeConstant, and its output, ShallowRecord, and its output, Shallow |
| conc-12 | Classic problems: producer-consumer, philosophers, readers-writers | Your toy workshop has one last evening | Output of PoisonPills -Pargs=onepill, PoisonPills.java, and its output, PoisonPills.java, ClosingTime, and its output, P |
| jmm-01 | Why your loop never stops: caches and reordering | You write stop, and Gina still packs | StopFlagDemo.java, Output of StopFlagDemo, The fix, in Java and in Kotlin, Output of StopFlagDemo with -Xint, What the c |
| jmm-02 | Happens-before, the rules that matter | Wendy writes a new dose, and Victor gives the old | StopFlagDemo, The chain, LockScopeDemo.java, Measured on the test Mac, LedgerTotals, SleepIsNotJoinDemo.java, Output of  |
| jmm-03 | volatile: what it gives you and what it doesn't | Tigers and children share one narrow path | HalfVolatileDemo, Output of HalfVolatileDemo, Three promises of volatile, The visitor count, Output of VolatileCounterDe |
| jmm-04 | Safe publication, final fields and escaping this | Glen has the folder, and the fuel page is empty | Publish a rate card, Output of HalfBuiltDemo, Output with only C1, jcstress BasicJMM_08_Finals, RateCardRegistry, Safe p |
| jmm-05 | Lazy init done right: double-checked locking and holders | The door is open, and the cave is dark | A double check on a plain field, Output of BrokenDclDemo, only C1, The correct double check, Output of DclDemo, A synchr |
| jmm-06 | VarHandles and memory ordering modes | The medicine lies in the harbor, and Meg waits | PlainGetDemo, SettlementSlot.java, The four access modes, Output of ModesDemo, HandoffDemo, Output of ReadyFlagDemo, Rel |
| exec-01 | Why pools: Executor, ExecutorService and shutdown | Your kitchen opens tonight, and must close at midnight | ThreadPerTaskDemo.java, Output of ThreadPerTaskDemo, Output of NoLimitDemo, A fixed pool, Output of SwallowDemo, Output  |
| exec-02 | Inside ThreadPoolExecutor: core, max, queue, rejection | Seven orders arrive in one break | PoolPuzzleDemo.java, Output of PoolPuzzleDemo, Executors, Executors.java in JDK 25, and the output, A scratch test on th |
| exec-03 | Sizing a pool: CPU-bound, IO-bound and Little's law | Your bakery must choose how many bakers to hire | Output of CpuBoundDemo, Cores on the test Mac, From Java Concurrency in Practice, Output of IoBoundDemo, Little's law, T |
| exec-04 | Callable, Future, cancellation and interruption | Sam orders a burger and gets ticket 42 | Callable and Future, Output of TimeoutDemo, Output of CancelDemo, and the fix, Output of CancelDemo, Output of CancelSta |
| exec-05 | Scheduled executors: fixed rate vs fixed delay | In thick fog, the ships need your horn | ScheduledExecutorService, Output of ThreeWaysDemo, Measured on the test Mac, Schedules.startTimes, the model of the lab, |
| exec-06 | CompletableFuture: composing async steps | You wait at the door, and the line grows | A Future and get(), NextStepDemo, StagesDemo, Output of StagesDemo, CombineDemo chain, CombineDemo, Output of SharedPool |
| exec-07 | CompletableFuture: errors, timeouts and fan-out | The steak burns, and three helpers do no work | ErrorPathDemo, shortened, HandlersDemo, shortened, WrapDemo, shortened, Take the cause first, Output of KeepsRunningDemo |
| exec-08 | ForkJoinPool, work stealing and parallel streams | Your town needs the count before midnight | WorkStealingDemo.java, Output of WorkStealingDemo, WorkStealingDemo, -Pargs=wrong, Measured on the test Mac, Output of S |
| vt-01 | The thread-per-request wall | It rains, and no taxi is free | One checkout of the shop, The arithmetic, and WallDemo, Little's law, Output of ThreadCostDemo (cut down), Output of the |
| vt-02 | How virtual threads work: carriers and continuations | Tess comes back, and she starts again | ContinuationDemo.java, Output of ContinuationDemo, Two carriers, three virtual threads, Output of CarrierDemo (cut down) |
| vt-03 | Using virtual threads: one per task, limits with semaphores | Your park opens for the holidays | BuildersDemo.java, saveAll, a fan-out, Output of NoLimitDemo, PoolVsSemaphoreDemo, OrderStore.java, Output of PoolVsSema |
| vt-04 | Pinning, ThreadLocals and other traps | Hazel stays with a cat that only waits | RateCache.java, Output of PinningDemo (cut down), PriceList.java and PinningDemo, Output of NativePinDemo, Two commands, |
| vt-05 | Structured concurrency and scoped values | A hiker waits, and two checks must pass | LeakDemo.java, version A, Output of LeakDemo, Checkout.java, with the lab scope, Measured on the test Mac, FailFastScope |
| rx-01 | Why reactive: push, pull and backpressure | Wayne picks fast, Polly packs slowly | DrowningDemo.java, plain push, Output of DrowningDemo, org.reactivestreams, Output of DemandDemo, Output of RequestZeroD |
| rx-02 | Mono and Flux: nothing happens until you subscribe | Howard needs one black suit for his concert | Flux and Mono, Output of FirstFluxDemo, Output of AssemblyDemo, Output of ThreePassesDemo, AssemblyDemo, the wrong half, |
| rx-03 | Transforming streams: map, flatMap, concatMap | Nancy needs her album before the plane leaves | MapFilterDemo.java, Output of MapFilterDemo, MapFilterDemo, part two, MapVsFlatMapDemo.java, Output of MapVsFlatMapDemo, |
| rx-04 | Combining streams: zip, merge, concat, combineLatest | Roger needs a gift before the ferry leaves | FourWaysDemo.java, Output of FourWaysDemo, Output of MergeConcatDemo, Measured on the test Mac, Output of FanOutDemo, Fa |
| rx-05 | Errors, retries and timeouts | The newspaper must be out before the storm | ErrorsDemo, Output of ErrorsDemo, Measured on the test Mac, SkipBadItemsDemo, SkipBadItemsDemo, the fix, Output of Retry |
| rx-06 | Schedulers: publishOn, subscribeOn and blocking calls | Zack needs beds for his team tonight | Output of ThreadTourDemo, PublishSubscribeDemo, Output of SchedulersDemo, BlockingCallDemo, run 2, BlockingCallDemo, run |
| rx-07 | Backpressure in practice | Patsy cooks for the lifeboat, and Wilma asks for fish | Output of DemandDemo, DemandDemo, run 1, Output of LimitRateDemo, The night report, Output of OverflowDemo, Output of Ba |
| rx-08 | Hot and cold publishers, Sinks, and StepVerifier | Holly's dog is lost, and the town must know | Output of HotColdDemo, Java, Output of SinksDemo, Output of SinkRaceDemo, SinkRaceDemo.java, Output of StepVerifierDemo, |
| co-01 | Suspend functions from zero | Five pots must simmer, and Tom cooks alone | Output of SleepVsDelay, Kotlin, Output of WhichThread, Output of javap, Output of CallbackBridge |
| co-02 | Builders: launch, async, runBlocking, coroutineScope | A dinner tonight, and Nora is the only cook | Kotlin, Output of LaunchAndAsync, Kotlin: the mistake, ScopeWaits, Output of ScopeWaits fail, SequentialVsConcurrent, Ru |
| co-03 | Structured concurrency: scopes, jobs and the tree | Your family comes, and no pot may cook on | JobTree.kt, Output of JobTree, FailureSpreads.kt, Output of FailureSpreads, Output of CancelGoesDown, Output of CancelGo |
| co-04 | Dispatchers and the coroutine context | Emma cooks, and each helper has a place | Kotlin, Output of WhereDoesItRun, BlockingOnDefault, Output of BakeryBudget, BakeryBudget, Output of BlockingBudgets, Ou |
| co-05 | Cancellation and timeouts | The dinner is off, and the work goes on | Output of HearACancel, Kotlin: the mistake, Output of CancelABusyLoop, SwallowedCancellation, CleanupAfterCancel, Timeou |
| co-06 | Exceptions: launch vs async, SupervisorJob, handlers | Zoe cooks lunch before the bake sale | AsyncFailsWithoutAwait.kt, Output of AsyncFailsWithoutAwait, The Java twin, HandlerOnlyAtRoot.kt, Output of HandlerOnlyA |
| co-07 | Flow basics: cold streams and operators | Sally reads the diary only when somebody listens | ColdFlow.kt, Output of ColdFlow, EmitWaits.kt, Output of EmitWaits, Kotlin, Output of OperatorOrder, FlowOnDemo, mode wr |
| co-08 | StateFlow, SharedFlow and hot streams | The flag shows the sea of now | Kotlin, Output of CurrentValue, Output of StateFlowConflation, StateFlowConflation, mode class, Output of LateListener,  |
| co-09 | Channels, select and pipelines | The shelf between Dora and Walter sets the pace | Kotlin, Output of ChannelCapacities, Output of LastPlate, LastPlate.kt and its output, FanOutFanIn.kt and its output, Fa |
| co-10 | Shared state and testing coroutines | Maya and Josh both read 41: a lost cup | Output of SharedCounter, SharedCounter.kt, ShoppingList.add, start code, Output of NotAMutex and FlourList, Output of Fl |
| flow-01 | A flow from scratch: two interfaces and a function call | Harry needs good shoes before his interview | Output of DinnerOrder, ToyFlow.kt, Output of ToyFlow, Output of StackDemo, Output of Backpressure, Output of OperatorCha |
| flow-02 | Inside flow { }: the three checks, and how operators are built | Sheila buys dresses for a large store | TransparencyTrap.kt, Builders.kt and Flow.kt, Output of ThreeChecks, Output of Invariants, SafeCollector.common.kt, Meas |
| flow-03 | Context and threads: flowOn, the invariant, and channelFlow | The line is long, and Colin reads slowly | Output of FlowOnOrder, HandMadeFlowOn.kt, Output of HandMadeFlowOn, Output of FlowOnThreads, Output of FlowOnCases, Outp |
| flow-04 | Buffering: buffer, conflate, collectLatest and fusion | Warren's telephone rings, and Naomi stands still | Output of AheadProbe, handMadeBuffer, Output of DropPolicies, Output of Conflate, Output of Fusion, Output of LatestJoin |
| flow-05 | Flattening and combining: flatMap, zip and combine | Ten cars wait, and you buy four lifts | mergeLanes, by hand, Output of Burners, Output of FlatMapTrio, Output of OvenDial, Output of SlowBoard, Output of OneFai |
| flow-06 | Errors, completion, retries and timeouts | Gavin's car is dead, and the wedding is today | Output of CatchNet, myCatch, by hand, Output of RetryReplay, Measured on the test Mac, CompletionCauses.kt, Output of Co |
| flow-07 | Hot flows in depth: SharedFlow, StateFlow and sharing | Ralph must not miss the last train | FastAndSlow.kt, Measured on the test Mac, OneTape.kt, NoticeBoard.kt, SharingTimeline.kt, SharingTraps.kt |
| io-01 | Blocking IO, threads and the C10K problem | Percy must catch the last bus | The echo server, Java, Output of ThreadPerConnectionDemo, jcmd thread dump, shortened, Measured on the test Mac, Readine |
| io-02 | NIO: buffers, channels and selectors | One tray carries each egg to the truck | Measured on the test Mac, The loop, Java, EchoLoopDemo.java |
| io-03 | Netty: the event loop and the channel pipeline | Tilly's doll must be whole by tomorrow | Server.kt, Measured on the test Mac, Output of PipelineDemo, shortened, Output of WriteStartDemo, Output of BlockingLoop |
| io-05 | Vert.x: event loops, verticles and the golden rule | The big sale starts, and the queue is long | OneAtATimeDemo.java, WeighingDesk.java, Output of ContextsDemo (cut down), Output of EventBusDemo (cut down), EventBusDe |
| io-06 | Quarkus on Vert.x: IO threads, workers and virtual threads | Rex has a bad tooth and an early train | PriceResource.java (no run in the lab), Output of DispatchDemo (cut down), DispatchRules (the model of the lab), Output  |
| io-07 | Jetty 12: acceptors, selectors and thread pools | A cold cabin on a ship at night | The server of the lab, Output of JettyThreadsDemo (cut down), Output of HandlerContractDemo (cut down), Echo (cut down), |
| io-08 | Zero-copy, epoll, io_uring, and choosing a server model | A village needs planks before the rain | The usual loop, Output of ZeroCopyDemo (cut down), Output of PartialTransferDemo (cut down), The loop of the lesson, Out |
| gen-01 | Generics from zero: type parameters | The sign needs a name, and gets a number | AnyBoxDemo.kt, TypedBoxDemo.kt, BoxDemo.kt, GenericFunDemo.kt, InferenceDemo.kt, RawTypeDemo.java, RawTypeDemo.kt |
| gen-02 | Bounds and constraints: upper bounds, where, T : Any | to write |  |
| gen-03 | Subtyping, and why List<String> is not List<Object> | to write |  |
| gen-04 | Covariance with out: producers | to write |  |
| gen-05 | Contravariance with in: consumers | to write |  |
| gen-06 | Use-site variance and type projections | to write |  |
| gen-07 | Star projection: when you don't know the type | to write |  |
| gen-08 | Type erasure and reified type parameters | to write |  |
| gen-09 | KClass, Class and type tokens | to write |  |
| gen-10 | Advanced generics: recursive bounds, T & Any, @UnsafeVariance | to write |  |
| fp-01 | Pure functions: the idea everything else builds on | to write |  |
| fp-02 | Function types, lambdas and closures | to write |  |
| fp-03 | Higher-order functions: functions in, functions out | to write |  |
| fp-04 | Collections without loops: map, filter, fold and friends | to write |  |
| fp-05 | Sequences: lazy pipelines, and where Java Streams fit | to write |  |
| fp-07 | Errors as values: sealed results, Result and Either | to write |  |
| fp-08 | Immutable data and a functional core | to write |  |
| pat-01 | Patterns in a modern language, and Singleton | to write |  |
| pat-02 | Factory Method and Abstract Factory | to write |  |
| pat-03 | Builder and Prototype | to write |  |
| pat-04 | Adapter and Facade | to write |  |
| pat-05 | Decorator and Proxy | to write |  |
| pat-06 | Composite, Bridge and Flyweight | to write |  |
| pat-07 | Strategy and Template Method | to write |  |
| pat-08 | Observer and Command | to write |  |
| pat-09 | State and Chain of Responsibility | to write |  |
| pat-10 | Visitor, Iterator, Mediator and Memento | to write |  |
| pat-11 | Concurrency patterns that tie it all together | to write |  |
| dop-01 | Records: transparent carriers for data | to write |  |
| dop-02 | Sealed types: hierarchies the compiler can check | to write |  |
| dop-03 | Pattern matching with switch and record patterns | to write |  |
| dop-04 | Data-oriented programming, and Project Valhalla | to write |  |
| kt-01 | Inline functions: noinline, crossinline and non-local returns | to write |  |
| kt-02 | Value classes and what they compile to | to write |  |
| kt-03 | Delegation: class delegation and delegated properties | to write |  |
| kt-04 | Type-safe DSLs with lambdas with receivers | to write |  |
| kt-05 | Contracts and context parameters | to write |  |
| kt-06 | Compiler plugins: all-open, no-arg and kotlinx.serialization | to write |  |
| cls-01 | Class loading: loaders, delegation, linking and initialization | to write |  |
| cls-02 | Reading bytecode: javap, the operand stack and Kotlin's output | to write |  |
| cls-03 | invokedynamic: how lambdas and string concatenation compile | to write |  |
| cls-04 | Dynamic proxies with java.lang.reflect.Proxy | to write |  |
| cls-05 | Generated proxies: Byte Buddy, Spring AOP and Quarkus interceptors | to write |  |
| cls-06 | Generating and transforming classes with the ClassFile API | to write |  |
| cls-07 | Java agents and instrumentation | to write |  |
| mem-01 | Where objects live: heap, stacks, metaspace and object headers | A flood comes, and the hall must hold everything | ProcessMemoryDemo, Thumbnail.java, Sizes on the test Mac, LayoutDemo, sizes in bytes, One flag moves the limit, -XX:+Use |
| mem-02 | Allocation, TLABs and escape analysis | to write |  |
| mem-03 | Reachability: strong, soft, weak and phantom references | to write |  |
| mem-04 | How garbage collectors work: generations and G1 | to write |  |
| mem-05 | Low-pause collectors: ZGC, Shenandoah, and choosing a GC | to write |  |
| perf-01 | From bytecode to machine code: interpreter, C1, C2 | to write |  |
| perf-02 | Inlining, deoptimization and intrinsics | to write |  |
| perf-04 | CPU caches, false sharing and @Contended | to write |  |
| boot-01 | Why the JVM starts slowly, and how to measure it | to write |  |
| boot-02 | Class data sharing and Project Leyden's AOT cache | to write |  |
| boot-03 | GraalVM native image and Quarkus native | to write |  |
| boot-04 | CRaC, and choosing a startup strategy | to write |  |
| ksp-01 | Code that writes code: what KSP is and where it runs | to write |  |
| ksp-03 | Reading declarations, types and annotations | to write |  |
| ksp-06 | Rounds, generated code and deferral | to write |  |

## Other lessons (36): short videos only

| Lesson | Title | Why it is not a concept lesson |
|---|---|---|
| cap1-01 | Design the ledger and make it correct | capstone build |
| cap1-02 | Run it on a pool you can reason about | capstone build |
| cap1-03 | Serve it with virtual threads | capstone build |
| cap2-01 | A Netty server that never blocks its loop | capstone build |
| cap2-02 | Fan out with coroutines, inside a deadline | capstone build |
| cap2-03 | Hold up under load | capstone build |
| cap3-01 | A sealed event model | capstone build |
| cap3-02 | A typed event bus | capstone build |
| cap3-03 | An API for Kotlin and Java callers | capstone build |
| cap4-01 | Wire classes by reflection | capstone build |
| cap4-02 | Add interceptors with proxies | capstone build |
| cap4-03 | Measure it, then make it start fast | capstone build |
| cap5-01 | Factories and a component, generated at build time | capstone build |
| cap5-02 | Wiring mistakes as compile errors | capstone build |
| cap5-03 | Measure the payoff, then meet the real tools | capstone build |
| conc-13 | Testing and debugging concurrent code | testing and debugging tools |
| exec-09 | Pools in production: names, errors, context, shutdown | production practice |
| vt-06 | Moving a blocking service to virtual threads | migration of a service |
| gen-11 | Generics workshop: a type-safe container and event bus | workshop build |
| io-04 | Netty in practice: codecs, flow control and leaks | Netty practice: codecs and leak checks |
| flow-08 | Bridges and tests: callbackFlow, Reactor and runTest | bridges and tests |
| co-11 | Coroutines meet Java: futures, Reactor, virtual threads | interop with Java APIs |
| mem-06 | Reading GC logs and sizing the heap in containers | reading GC logs and sizing |
| mem-07 | Hunting memory leaks: heap dumps, native memory and off-heap | leak hunting with tools |
| perf-03 | Benchmarking with JMH, and the traps it saves you from | benchmark tool |
| perf-05 | JDK Flight Recorder and Mission Control | profiling tool |
| perf-06 | async-profiler and flame graphs | profiling tool |
| perf-07 | A performance investigation, start to finish | investigation walk-through |
| perf-08 | Reading thread dumps: stuck, blocked and hot threads | reading thread dumps |
| fp-06 | Scope functions: let, run, with, apply and also, on purpose | choice between API functions |
| ksp-02 | Your first processor | first processor build |
| ksp-04 | Generating code with KotlinPoet | code generation library |
| ksp-05 | Errors, validation and helpful messages | error messages |
| ksp-07 | Incremental builds and processor options | build set-up and options |
| ksp-08 | Testing a processor | testing a processor |
| ksp-09 | Choosing the tool: KSP, reflection, kapt or a compiler plugin | choosing a tool |

Stories already written for other lessons (cap1-01, cap1-02, cap1-03, cap2-01, cap2-02, conc-13, exec-09, vt-06, io-04, flow-08, co-11) stay in `content/story/`. They are not rendered and do not show on the site.
