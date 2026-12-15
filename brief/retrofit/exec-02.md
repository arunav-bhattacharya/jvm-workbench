## exec-02 Inside ThreadPoolExecutor: core, max, queue, rejection

**Changed.** Six parts in place of four. The old first section had two concepts (the four rules, and
the order in which the tasks end); the old second section had two (a queue with no limit, and a
`SynchronousQueue`). Each is now one part. The opening, the closing and the aside are gone. New:
"Before you start", one figure for each part (six new ones; the old flow figure is gone), a box for
each part, and `analogy`, `in_your_world` and `mistake` as fields. The table of the four policies is
now a list and a figure. The video stays at section index 0, with the same subject (seven tasks
through four rules). The generator is `brief/gen/exec-02.py`.

**Lab code.** `PoolPuzzleDemo.java` and `PoolPuzzleDemo.kt`: each `done` line now starts with the
time in milliseconds (`  518 ms  task 1 done on pool-1-thread-1`), so the learner sees the two rounds.
No other lab file changed.

**Measured** (the test Mac, three runs each if not said).

- `PoolPuzzleDemo` (core 2, max 4, queue of 2, abort): the same seven `accepted` / `REJECTED` lines
  in each run. Tasks 1, 2, 5 and 6 ended at 510 to 527 ms, tasks 3 and 4 at 1,013 to 1,035 ms; all
  done in 1,032 to 1,037 ms (the old lesson: 1,050 ms). Task 3 ran on `pool-1-thread-1` each time.
- `-Pargs=unbounded`: 2 threads, 5 in the queue, 7 done; last task at 2,036 to 2,047 ms (old: 2,019).
- `-Pargs=handoff`: 4 threads, 3 rejected, done at 529 to 537 ms.
- `-Pargs='bounded caller'`: `task 7 done on main` at 528 to 530 ms, then `task 7 accepted`;
  `completed tasks: 6`. `discard`: `task 7 accepted`, six `done` lines. `oldest`: task 3 never ran,
  task 7 ran.
- A scratch copy with `ArrayBlockingQueue<>(3)`: no task rejected; tasks 6 and 7 got new threads;
  tasks 3, 4 and 5 ended at 1,006 to 1,025 ms; task 4 ended last each time.
- `KeepAliveDemo`: 0 threads before the tasks, 4 in the burst, `threads=2` first at 639 to 649 ms
  (the old lesson: 507 ms). With `core`: `threads=0` first at 794 to 800 ms.
- `AuthPoolConfigKt`: `threads before any task: 4`.
- Scratch bursts with tasks that wait (one run each): (2, 10, no limit) with 50 tasks: 2 threads, 48
  in the queue. (10, 100, no limit) with 50 tasks: 10 threads, 40 in the queue. (0, 4, no limit) with
  5 tasks: 1 thread, 4 in the queue. (2, 4, queue of 10) with 8 tasks: 2 threads, 6 in the queue.
  (3, 6, queue of 4) with 15 tasks: 6 threads, 4 in the queue, 5 rejected; with no limit: 3 threads,
  12 in the queue. (4, 8, queue of 16) with 30 tasks: 8 threads, 16 in the queue, 6 rejected.
- **A claim of the old lesson that the run did not confirm.** The old worked example said that with
  `CallerRunsPolicy` the caller runs tasks 25 to 30, "about 6 x 200 ms = 1.2 s". In the scratch test
  (30 tasks of 200 ms, pool 4/8/16), only 1 or 2 tasks ran on the caller, the loop took 209 to 414 ms,
  and all tasks ended after 830 to 837 ms. The lesson now gives these numbers and the reason.
- Scratch tests of the policies: `DiscardPolicy` with `submit(task).get(2 s)`: `TimeoutException`,
  `isDone=false`. `CallerRunsPolicy` after `shutdown()`: no exception, the task did not run.
  `AbortPolicy` after `shutdown()`: `RejectedExecutionException`. `allowCoreThreadTimeOut(true)` with
  a keep-alive time of 0: `IllegalArgumentException`.
- Lab: the stubs fail 12 tests of 12; `:executors:solutionTest` passes 12 of 12 for `l02`, two runs.
- The Kotlin twins, one run each: `PoolPuzzleDemoKt` (also with `bounded caller`) and
  `KeepAliveDemoKt` gave the same counts as the Java versions.
- Read in the JDK 25.0.5 `src.zip`: the lines of `newFixedThreadPool` and `newCachedThreadPool`, the
  three ways to queue in the documentation of `ThreadPoolExecutor`, the case of no worker after
  `offer`, and "no useful effect" in `ScheduledThreadPoolExecutor`.

**Video lines that the lesson no longer gives** (`videos/captions/Exec02PoolRules.vtt`, cue numbers).
No spoken number is wrong.

- 1 and 69: "Last time, ..." and "That's last lesson's manager". The lesson names no earlier lesson
  by its place.
- 4, 51, 57 (and the title in `content/videos/part1.json`): "a maximum of 64". The lesson uses a
  maximum of 100 with core 10 for this case (measured), and the maximum of 4 of the demo.
- 66: "nothing complains until the heap ... runs out". The lesson gives the text of the
  documentation (the queue can grow with no limit) and no claim about the heap.

**Not tested.** The example with 400 and 300 tasks in a second is a calculation, and the lesson says
so. HTTP status 503 for a rejected task in a web service. `setCorePoolSize` and `setMaximumPoolSize`
on a pool that runs. The minutes (65) are an estimate: 13 to read, 21 for the boxes, 15 for the lab,
6 for the questions, 4 for the drill, 5 for the video.

### Figures, second pass

- Part 1 (index 0). Was: system, isometric. Now: flow (question 5). Reason: one task goes through four rules in an order. The conditions are now on the arrows. The scene `brief/gen/iso/exec-02.js` had no other use, so it is deleted.
- Part 4 (index 3), round 2. Was: cards with words in rows and columns. Now: chart with one square for each task (question 1). Reason: the place of each of the seven tasks is the result; a grid of words is not a figure.
- Part 5 (index 4), round 2. Was: cards with words in rows and columns. Now: compare (question 3). Reason: task 7 goes back to main or is lost. The results of the two other policies are in the caption and in the text; a grid of words is not a figure.
