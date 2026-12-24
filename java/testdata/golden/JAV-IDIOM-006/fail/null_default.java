// java-kind: library

package com.example;

public class NullDefault {
    enum Color {
        RED, GREEN, BLUE
    }

    int rank(Color color) {
        return switch (color) {
            case RED -> 1;
            case GREEN -> 2;
            case BLUE -> 3;
            case null, default -> 0;
        };
    }
}
