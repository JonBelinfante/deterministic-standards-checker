// java-kind: library

package com.example;

public class FlagAsDo {
    void render(boolean compact) {
        do {
            step();
        } while (compact);
    }

    void step() {
    }
}
