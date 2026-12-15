package workbench.reactive.l01

import org.reactivestreams.Subscriber
import org.reactivestreams.Subscription
import reactor.core.publisher.Flux

/** One conversation: an oven with 3 loaves ready, and a packer that asks for 2 loaves at a time. */
fun main() {
    val oven = Flux.just("loaf-1", "loaf-2", "loaf-3")
    val packer = Packer()

    println("packer: subscribe")
    oven.subscribe(packer)
    println("        (3 loaves are ready, and no loaf moves)")
    packer.ask(2)
    println("        (loaf-3 is ready, and it does not come)")
    packer.ask(2)
}

private class Packer : Subscriber<String> {
    private lateinit var subscription: Subscription

    fun ask(n: Long) {
        println("packer: request($n)")
        subscription.request(n)
    }

    override fun onSubscribe(s: Subscription) { subscription = s; println("oven:   onSubscribe") }
    override fun onNext(loaf: String) = println("oven:   onNext($loaf)")
    override fun onError(t: Throwable) = println("oven:   onError($t)")
    override fun onComplete() = println("oven:   onComplete")
}
