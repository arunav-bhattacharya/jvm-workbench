package workbench.concurrency.l04

// A synchronized method calls another synchronized method on the same object.
open class SavingsAccount {
    private var balanceCents = 10_000L

    @Synchronized open fun withdraw(cents: Long) {
        println("withdraw: holds the lock? ${Thread.holdsLock(this)}")
        if (canCover(cents)) balanceCents -= cents    // takes the same lock again
    }

    @Synchronized fun canCover(cents: Long): Boolean {
        println("canCover: holds the lock? ${Thread.holdsLock(this)}")
        return balanceCents >= cents
    }
}

class AuditedSavingsAccount : SavingsAccount() {
    @Synchronized override fun withdraw(cents: Long) {
        println("audit:    holds the lock? ${Thread.holdsLock(this)}")
        super.withdraw(cents)                        // and again, through super
    }
}

fun main() {
    val account = AuditedSavingsAccount()
    account.withdraw(2_500)
    println("main:     holds the lock? ${Thread.holdsLock(account)}")
    println("done: no thread waited for a lock that it held")
}
