// java-kind: library

package com.example;

public class GuardedLabel {
    sealed interface Shape permits Circle, Square {
    }

    record Circle(int radius) implements Shape {
    }

    record Square(int side) implements Shape {
    }

    int measure(Shape shape) {
        return switch (shape) {
            case Circle circle when circle.radius() > 0 -> circle.radius();
            case Square square -> square.side();
            default -> 0;
        };
    }
}
