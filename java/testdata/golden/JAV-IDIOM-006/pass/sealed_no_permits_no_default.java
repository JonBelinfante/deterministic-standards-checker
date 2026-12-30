// java-kind: library

package com.example;

public class SealedNoPermitsNoDefault {
    sealed interface Shape {
    }

    record Circle(int radius) implements Shape {
    }

    record Square(int side) implements Shape {
    }

    int measure(Shape shape) {
        return switch (shape) {
            case Circle circle -> circle.radius();
            case Square square -> square.side();
        };
    }
}
