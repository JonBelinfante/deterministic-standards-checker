// java-kind: library

package com.example;

public class TryAt4 {
    void run(int n) {
        try {
            if (n > 1) {
                if (n > 2) {
                    if (n > 3) {
                        step();
                    }
                }
            }
        } finally {
            step();
        }
    }

    void step() {
    }
}
