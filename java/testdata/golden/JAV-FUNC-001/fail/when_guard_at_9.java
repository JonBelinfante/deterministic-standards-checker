// java-kind: library

package com.example;

public class WhenGuardAt9 {
    int measure(Object value) {
        int size = switch (value) {
            case String text when text.isEmpty() -> 0;
            case String text -> 1;
            default -> 2;
        };
        if (size == 0) {
            step();
        }
        if (size == 1) {
            step();
        }
        if (size == 2) {
            step();
        }
        if (size == 3) {
            step();
        }
        return size;
    }

    void step() {
    }
}
