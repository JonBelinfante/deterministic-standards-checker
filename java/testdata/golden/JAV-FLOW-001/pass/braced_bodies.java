// java-kind: library

package com.example;

public class BracedBodies {
    void run(boolean ready, int[] values) {
        if (ready) {
            step();
        } else {
            step();
        }
        for (int i = 0; i < values.length; i++) {
            step();
        }
        for (int value : values) {
            step();
        }
        while (ready) {
            step();
        }
        do {
            step();
        } while (ready);
    }

    void step() {
    }
}
