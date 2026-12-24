// java-kind: library

package com.example;

public class SwitchExpressionAt3 {
    void run(int n) {
        int size = switch (n) {
            case 1 -> {
                if (n > 0) {
                    if (n > 1) {
                        step();
                    }
                }
                yield 1;
            }
            default -> 0;
        };
        step();
    }

    void step() {
    }
}
