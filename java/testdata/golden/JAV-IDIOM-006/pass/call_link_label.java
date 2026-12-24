// java-kind: library

package com.example;

public class CallLinkLabel {
    enum Color {
        RED, GREEN, BLUE
    }

    int rank(Color color) {
        return switch (color) {
            case Color.valueOf("RED") -> 1;
            case GREEN -> 2;
            case BLUE -> 3;
            default -> 0;
        };
    }
}
