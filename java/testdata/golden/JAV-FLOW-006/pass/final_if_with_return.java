// java-kind: library

package com.example;

public class FinalIfWithReturn {
    void run(boolean ready) {
        step();
        if (ready) {
            step();
            return;
        }
    }

    void step() {
    }
}
