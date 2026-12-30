// java-kind: library

package com.example;

public class NestedIfWithoutBraces {
    void run(boolean ready, boolean late) {
        if (ready)
            if (late)
                step();
    }

    void step() {
    }
}
