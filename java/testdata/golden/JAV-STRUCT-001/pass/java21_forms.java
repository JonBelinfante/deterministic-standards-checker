// java-kind: library

package com.example;

public sealed interface Java21Forms permits Java21Forms.Circle, Java21Forms.Square {

    record Circle(String name) implements Java21Forms { }

    record Square(String name) implements Java21Forms { }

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
