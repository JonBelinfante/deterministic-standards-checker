// java-kind: library

package com.example;

public class EarlyReturn {
    void run(boolean ready) {
        if (!ready) {
            return;
        }
        step();
    }

    void step() {
    }
}
