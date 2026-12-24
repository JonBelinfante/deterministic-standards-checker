// java-kind: library

package com.example;

public class ArrayPatternLabel {
    sealed interface Shape permits Circle, Square {
    }

    record Circle(int radius) implements Shape {
    }

    record Square(int side) implements Shape {
    }

    int size(Object value) {
        return switch (value) {
            case int[] numbers -> numbers.length;
            case Circle circle -> circle.radius();
            default -> 0;
        };
    }
}
