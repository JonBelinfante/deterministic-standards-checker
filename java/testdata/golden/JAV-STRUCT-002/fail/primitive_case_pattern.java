// java-kind: library

package com.example;

public class PrimitiveCasePattern {
    String describe(Object o) {
        return switch (o) {
            case int i -> "int";
            default -> "other";
        };
    }
}
