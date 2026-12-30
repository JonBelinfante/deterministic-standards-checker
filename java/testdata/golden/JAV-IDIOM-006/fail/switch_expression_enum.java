// java-kind: library

package com.example;

public class SwitchExpressionEnum {
    enum Color {
        RED, GREEN, BLUE
    }

    int rank(Color color) {
        return switch (color) {
            case RED -> 1;
            case GREEN -> 2;
            case BLUE -> 3;
            default -> 0;
        };
    }
}
