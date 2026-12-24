// java-kind: library

package com.example;

public class QualifiedConstants {
    enum Color {
        RED, GREEN, BLUE
    }

    int rank(Color color) {
        return switch (color) {
            case Color.RED -> 1;
            case Color.GREEN -> 2;
            case Color.BLUE -> 3;
            default -> 0;
        };
    }
}
