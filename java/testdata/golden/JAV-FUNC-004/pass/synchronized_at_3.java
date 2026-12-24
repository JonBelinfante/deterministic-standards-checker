// java-kind: library

package com.example;

public class SynchronizedAt3 {
    void run(int n) {
        synchronized (this) {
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
