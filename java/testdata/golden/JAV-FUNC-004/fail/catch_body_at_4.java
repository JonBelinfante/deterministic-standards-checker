// java-kind: library

package com.example;

public class CatchBodyAt4 {
    void run(int n) {
        try {
            step();
        } catch (RuntimeException error) {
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
