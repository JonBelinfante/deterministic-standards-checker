// java-kind: library

package com.example;

public class NoDefaultAllReturn {
    sealed interface Shape permits Circle, Square {
    }

    record Circle(int radius) implements Shape {
    }

    record Square(int side) implements Shape {
    }

    int measure(Shape shape) {
        switch (shape) {
            case Circle circle -> {
                return circle.radius();
            }
            case Square square -> {
                return square.side();
            }
        }
    }
}
