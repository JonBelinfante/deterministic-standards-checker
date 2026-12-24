// java-kind: library

package com.example;

public class FinallyBodyAt4 {
    void run(int n) {
        try {
            step();
        } finally {
            if (n > 1) {
                if (n > 2) {
                    if (n > 3) {
                        step();
                    }
                }
            }
        }
    }

    void step() {
    }
}
