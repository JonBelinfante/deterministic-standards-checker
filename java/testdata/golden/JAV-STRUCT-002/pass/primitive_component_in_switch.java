// java-kind: library

package com.example;

public class PrimitiveComponentInSwitch {
    record Point(int x, int y) { }

    String describe(Object o) {
        return switch (o) {
            case Point(int x, int y) -> "point";
            default -> "other";
        };
    }
}
