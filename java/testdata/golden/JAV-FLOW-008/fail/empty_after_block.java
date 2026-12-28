// java-kind: library

package com.example;

public class EmptyAfterBlock {
    void run(boolean ready) {
        if (ready) {
            step();
        };
    }

    void step() {
    }
}
