// java-kind: library

package com.example;

public class NullLabelBesidePatterns {
    sealed interface Shape permits Circle, Square {
    }

    record Circle(int radius) implements Shape {
    }

    record Square(int side) implements Shape {
    }

    int measure(Shape shape) {
        return switch (shape) {
            case null -> 0;
            case Circle circle -> circle.radius();
            case Square square -> square.side();
            default -> 0;
        };
    }
}
