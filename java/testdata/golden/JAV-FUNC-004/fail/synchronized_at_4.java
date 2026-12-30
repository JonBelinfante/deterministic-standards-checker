// java-kind: library

package com.example;

public class SynchronizedAt4 {
    void run(int n) {
        synchronized (this) {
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
