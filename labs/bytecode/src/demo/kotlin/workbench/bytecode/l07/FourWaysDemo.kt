package workbench.bytecode.l07

import net.bytebuddy.ByteBuddy
import net.bytebuddy.agent.ByteBuddyAgent
import net.bytebuddy.agent.builder.AgentBuilder
import net.bytebuddy.asm.Advice
import net.bytebuddy.description.method.MethodDescription
import net.bytebuddy.implementation.MethodDelegation
import net.bytebuddy.implementation.bind.annotation.AllArguments
import net.bytebuddy.implementation.bind.annotation.Origin
import net.bytebuddy.implementation.bind.annotation.RuntimeType
import net.bytebuddy.implementation.bind.annotation.SuperCall
import net.bytebuddy.matcher.ElementMatchers.`is`
import net.bytebuddy.matcher.ElementMatchers.isDeclaredBy
import net.bytebuddy.matcher.ElementMatchers.named
import net.bytebuddy.matcher.ElementMatchers.namedOneOf
import java.lang.reflect.Method
import java.lang.reflect.Proxy
import java.util.concurrent.Callable

interface KBoard {
    fun play(cue: String)
    fun playAll(cues: List<String>)
}

open class KFourBoard : KBoard {
    override fun play(cue: String) {}                                // an override is open in an open class
    override fun playAll(cues: List<String>) { for (cue in cues) this.play(cue) }
}

object KSeen {
    @JvmField var calls = 0
}

object KFourAdvice {
    @JvmStatic @Advice.OnMethodEnter fun enter() { KSeen.calls++ }
}

class KOnTheObject {
    @RuntimeType fun intercept(@SuperCall original: Callable<*>): Any? {
        KSeen.calls++
        return original.call()
    }
}

class KForwarding(private val target: Any) {
    @RuntimeType fun intercept(@Origin m: Method, @AllArguments args: Array<Any?>): Any? {
        KSeen.calls++
        return m.invoke(target, *args)
    }
}

/** One call of playAll with three cues makes four calls. How many of them does each tool see? */
fun main() {
    val cues = listOf("SQ-1", "SQ-2", "SQ-3")
    val board = KFourBoard()

    val proxy = Proxy.newProxyInstance(KBoard::class.java.classLoader, arrayOf(KBoard::class.java)) { _, m, a ->
        KSeen.calls++
        m.invoke(board, *(a ?: emptyArray()))
    } as KBoard
    show("JDK proxy", proxy, cues)
    show("subclass that forwards", subclass(KForwarding(board)), cues)
    show("subclass is the object", subclass(KOnTheObject()), cues)

    val start = System.nanoTime()
    AgentBuilder.Default()
        .disableClassFormatChanges()
        .with(AgentBuilder.RedefinitionStrategy.RETRANSFORMATION)
        .type(`is`(KFourBoard::class.java))
        .transform { b, _, _, _, _ ->
            b.visit(Advice.to(KFourAdvice::class.java).on(namedOneOf("play", "playAll")))
        }
        .installOn(ByteBuddyAgent.install())
    val ms = (System.nanoTime() - start) / 1_000_000
    show("agent with advice", board, cues)                           // the first object, with no proxy
    println("the agent needed $ms ms")
}

private fun show(tool: String, board: KBoard, cues: List<String>) {
    KSeen.calls = 0
    board.playAll(cues)
    println("%-24s sees %d of 4 calls".format(tool, KSeen.calls))
}

private fun subclass(interceptor: Any): KBoard = ByteBuddy().subclass(KFourBoard::class.java)
    .method(isDeclaredBy<MethodDescription>(KFourBoard::class.java))
    .intercept(MethodDelegation.withDefaultConfiguration().filter(named<MethodDescription>("intercept")).to(interceptor))
    .make().load(KFourBoard::class.java.classLoader).loaded
    .getDeclaredConstructor().newInstance()
