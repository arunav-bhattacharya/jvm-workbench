// version 2: the same interface, now sealed, and Donate is not in the list
public sealed interface Request permits Borrow {}

record Borrow(String isbn) implements Request {}
