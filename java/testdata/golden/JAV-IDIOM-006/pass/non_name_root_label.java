// java-kind: library

package com.example;

public class NonNameRootLabel {
    enum Color {
        RED, GREEN, BLUE
    }

    int rank(Color color) {
        return switch (color) {
            case this.RED -> 1;
            case GREEN -> 2;
            case BLUE -> 3;
            default -> 0;
        };
    }
}
