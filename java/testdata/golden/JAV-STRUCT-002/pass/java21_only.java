// java-kind: library

package com.example;

public sealed interface Java21Only permits Java21Only.Circle, Java21Only.Square {

    record Circle(String name) implements Java21Only { }

    record Square(String name) implements Java21Only { }

    static String describe(Object o) {
        var text = """
            hello
            """;
        return switch (o) {
            case Circle(String name) when name.isEmpty() -> text;
            case Circle c -> c.name();
            case null, default -> "other";
        };
    }
}
