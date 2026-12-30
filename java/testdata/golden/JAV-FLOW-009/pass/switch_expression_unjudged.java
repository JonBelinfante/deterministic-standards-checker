// java-kind: library

package com.example;

public class SwitchExpressionUnjudged {
    enum Color {
        RED, GREEN, BLUE
    }

    int rank(Color color) {
        return switch (color) {
            case RED -> 1;
            case GREEN -> 2;
        };
    }

    int speed(String mode) {
        return switch (mode) {
            case "fast" -> 1;
        };
    }
}
