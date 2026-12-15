package workbench.patterns.l06

// The worked example: four notice classes with two reasons to change, and then the same notices with a bridge.

// two services that we cannot change. Each has its own method and its own arguments.
class TextService { fun text(phone: String, words: String) = println("SMS   $phone: $words") }
class MailServer { fun mail(address: String, subject: String, words: String) = println("EMAIL $address [$subject]: $words") }

// before: one class for each pair of a notice and a channel
class OnItsWaySms(private val texts: TextService, private val order: String) { fun send(to: String) = texts.text(to, "order $order is on its way") }
class OnItsWayEmail(private val mail: MailServer, private val order: String) { fun send(to: String) = mail.mail(to, "Your order", "order $order is on its way") }
class SoldOutSms(private val texts: TextService, private val item: String) { fun send(to: String) = texts.text(to, "$item is sold out") }
class SoldOutEmail(private val mail: MailServer, private val item: String) { fun send(to: String) = mail.mail(to, "Your order", "$item is sold out") }

// after, side 1: how the words travel. Each channel is an adapter for one service.
fun interface Channel { fun deliver(to: String, words: String) }
class Sms(private val texts: TextService) : Channel {
    override fun deliver(to: String, words: String) = texts.text(to, words)
}
class Email(private val mail: MailServer) : Channel {
    override fun deliver(to: String, words: String) = mail.mail(to, "Your order", words)
}

// after, side 2: what the shop says. Each notice has a channel.
class OnItsWay(private val channel: Channel, private val order: String) {
    fun send(to: String) = channel.deliver(to, "order $order is on its way")
}
class SoldOut(private val channel: Channel, private val item: String) {
    fun send(to: String) = channel.deliver(to, "$item is sold out")
}

fun main() {
    OnItsWaySms(TextService(), "7781").send("Ana")
    OnItsWay(Sms(TextService()), "7781").send("Ana")
    OnItsWay(Email(MailServer()), "7781").send("Ana")

    val sent = mutableListOf<String>()
    SoldOut({ to, words -> sent += "$to: $words" }, "rye bread").send("Ben")                  // a channel for a test
    println("a test got $sent")
}
