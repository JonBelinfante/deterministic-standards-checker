// java-kind: library

package com.example;

public class CatchBodyAt3 {
    void run(int n) {
        try {
            step();
        } catch (RuntimeException error) {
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
