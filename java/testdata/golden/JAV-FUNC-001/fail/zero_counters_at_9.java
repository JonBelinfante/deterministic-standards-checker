// java-kind: library

package com.example;

public class ZeroCountersAt9 {
    int run(int n) {
        int total = 0;
        for (int index = 0; index < n; index++) {
            if (index == 1) {
                continue;
            } else {
                total = total + 1;
            }
            if (index == 2) {
                break;
            }
        }
        try {
            step();
        } finally {
            step();
        }
        int size = switch (n) {
            default -> {
                yield 1;
            }
        };
        total = total + size;
        if (n == 3) {
            return 1;
        }
        if (n == 4) {
            throw new IllegalStateException();
        }
        if (n == 5) {
            return 2;
        }
        if (n == 6) {
            return 3;
        }
        return total;
    }

    void step() {
    }
}
