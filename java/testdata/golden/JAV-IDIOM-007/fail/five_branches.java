// java-kind: library

package com.example;

public class FiveBranches {
    void run(Object value) {
        if (value instanceof String) {
            step();
        } else if (value instanceof Integer) {
            step();
        } else if (value instanceof Long) {
            step();
        } else if (value instanceof Double) {
            step();
        } else if (value instanceof Boolean) {
            step();
        }
    }

    void step() {
    }
}
