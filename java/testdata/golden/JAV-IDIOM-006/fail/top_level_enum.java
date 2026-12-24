// java-kind: library

package com.example;

public enum TopLevelEnum {
    RED, GREEN, BLUE;

    int rank() {
        return switch (this) {
            case RED -> 1;
            case GREEN -> 2;
            case BLUE -> 3;
            default -> 0;
        };
    }
}
