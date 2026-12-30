// java-kind: library

package com.example;

public class ValueUsedDirectly {
    void run(boolean done) {
        if (done) {
            step();
        }
        if (!done) {
            step();
        }
    }

    void step() {
    }
}
