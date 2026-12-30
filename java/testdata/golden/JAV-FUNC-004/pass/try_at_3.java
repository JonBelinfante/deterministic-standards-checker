// java-kind: library

package com.example;

public class TryAt3 {
    void run(int n) {
        try {
            if (n > 1) {
                if (n > 2) {
                    step();
                }
            }
        } finally {
            step();
        }
    }

    void step() {
    }
}
