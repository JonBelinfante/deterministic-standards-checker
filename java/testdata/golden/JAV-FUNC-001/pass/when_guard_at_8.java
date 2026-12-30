// java-kind: library

package com.example;

public class WhenGuardAt8 {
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
        return size;
    }

    void step() {
    }
}
