## cls-05 Generated proxies: Byte Buddy, Spring AOP and Quarkus interceptors

**Changed.** Six parts in place of four. The old part 1 is now the subclass (part 1, with the video) and the rule of `final`
(part 2). The old part 2 is now the two models (part 3) and the empty fields of the proxy (part 4). Spring is part 5, and
Quarkus is part 6. The opening, the closing, the aside and the bold rules are gone. New: "Before you start" (cls-04, cls-01,
pat-05), one figure for each part, the analogy, "In your work", the mistake. The lab has five steps. The minutes: 70.

**Figures.** No isometric scene: in no part is question 6 the first "yes". The two models are the same call in two versions.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The interceptor decides when the original body runs | sequence, 3 parties | caller, subclass and interceptor talk in turns (question 4) |
| 2 | A final method has no override, so the interceptor never sees it | anatomy | one class and its methods (question 2) |
| 3 | With two objects, the call of `check` does not go through the overrides | compare, two panels | the same call in the two models (question 3) |
| 4 | A final method runs on the proxy, and the fields of the proxy are empty | compare, two panels | the same work with an open and a final method (question 3) |
| 5 | The proxy sees `bookAll`, and never the two calls of `book` | sequence, 3 parties | controller, proxy and bean talk in turns (question 4) |
| 6 | In Quarkus, a call on `this` goes back to the interceptors | flow | one call goes through four stages, and one goes back (question 5) |

**Lab code** (`labs/bytecode/src/demo/.../l05/`; no stub, solution or test changed). New, each in Java and Kotlin:
`HandSubclassDemo`, `OverrideRulesDemo`, `OwnFieldsDemo`, `TransactionDemo`, `RebaseDemo`, `SubclassCostDemo`.
Solutions: 6 of 6 pass. Stubs: 6 of 6 fail with `NotImplementedError`, as lab step 1 says.

**Measured** (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, kotlinc 2.4.21, Byte Buddy 1.18.17; each command one time).

- `TwoModelsDemo`, also with a final `check`. `OverrideRulesDemo`, also with the keyword removed. The twins.
- `OwnFieldsDemo`: the `NullPointerException` of a final method, and no error with a real constructor.
- `TransactionDemo`: 1, 0 and 2 transactions; 1, 1 and 3 with the annotation on `bookAll`.
- `SubclassCostDemo`, three times: first class 178 to 200 ms, second 8.7 to 11.2 ms; calls 0.4, 1.4 and 4.6 to 4.8 ns.
  Kotlin: 2.2 to 2.4 ns in place of 1.4.
- `javap -p` of `BoxOffice` and `KBookings`.

**From a source, and not from a run** (each read now, and the text says it). Spring: which proxy, what it cannot take over,
Objenesis, calls on `this` (reference documentation); the default of Spring Boot (`AopAutoConfiguration` 3.5.0); the name
`$$SpringCGLIB$$` (`SpringNamingPolicy`). Quarkus: self-interception, client proxies, `transform-unproxyable-classes` (the
two CDI guides). ArC makes the bean from the subclass (`BeanGenerator`, `SubclassGenerator`). `kotlin-spring` (Kotlin
documentation). cglib (its README). Hibernate (its introduction).

**Facts that changed.** "The subclass is the bean" in ArC was an inference. It now has the source code of ArC behind it. The
times are new. New: a method that is visible only in the package is not taken over, because of the second class loader.

**Removed.** Static methods and producer methods in Quarkus, `@Proxyable` of Spring 7, `AopContext.currentProxy`, the
injection of a bean into itself, protected methods since Spring 6: details of the frameworks with no demo. "The constructor
ran twice in Spring 3.2": the demo shows the two runs. The plugin kotlin-jpa: kt-06.

**Not tested.** No run with Spring, Quarkus or Hibernate: the lab does not have them. Linux. "In your work" is advice. The
drill and the panel "compare" have no demo of their own. The minutes (70) are an estimate. The page was not built.

**Video (`videos/captions/Cls05Bytebuddy.vtt`, section 0): no spoken line is wrong.** "YUk6Nqln" is the name of one run; the
lesson shows another one. The video stays at part 1.
