// java-kind: library

package com.example;

public class TwoPrimitiveCasePatterns {
    String describe(Object o) {
        return switch (o) {
            case int i -> "int";
            case long n -> "long";
            default -> "other";
        };
    }
}
