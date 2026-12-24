// java-kind: library

package com.example;

public class SealedMissingSubtype {
    sealed interface Shape permits Circle, Square {
    }

    record Circle(int radius) implements Shape {
    }

    record Square(int side) implements Shape {
    }

    int measure(Shape shape) {
        return switch (shape) {
            case Circle circle -> circle.radius();
            default -> 0;
        };
    }
}
