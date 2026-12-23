// java-kind: library

package com.example;

public class SwitchExpressionAt9 {
    int measure(int n) {
        int size = switch (n) {
            case 1 -> 10;
            case 2 -> 20;
            case 3 -> 30;
            default -> 0;
        };
        if (size == 10) {
            step();
        }
        if (size == 20) {
            step();
        }
        if (size == 30) {
            step();
        }
        if (size == 40) {
            step();
        }
        return size;
    }

    void step() {
    }
}
