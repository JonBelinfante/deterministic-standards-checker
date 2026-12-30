// java-kind: library

package com.example;

public class FinallyBodyAt3 {
    void run(int n) {
        try {
            step();
        } finally {
            if (n > 1) {
                if (n > 2) {
                    step();
                }
            }
        }
    }

    void step() {
    }
}
