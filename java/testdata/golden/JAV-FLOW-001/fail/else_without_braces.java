// java-kind: library

package com.example;

public class ElseWithoutBraces {
    void run(boolean ready) {
        if (ready) {
            step();
        } else
            step();
    }

    void step() {
    }
}
