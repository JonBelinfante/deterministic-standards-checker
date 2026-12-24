// java-kind: library

package com.example;

public class LocalBooleanNotParameter {
    void render(int size) {
        boolean compact = size > 0;
        if (compact) {
            step();
        }
    }

    void step() {
    }
}
