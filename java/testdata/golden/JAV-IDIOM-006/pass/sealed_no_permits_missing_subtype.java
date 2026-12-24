// java-kind: library

package com.example;

public class SealedNoPermitsMissingSubtype {
    sealed interface Shape {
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
