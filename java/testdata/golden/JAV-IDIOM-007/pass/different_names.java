// java-kind: library

package com.example;

public class DifferentNames {
    void run(Object value, Object other) {
        if (value instanceof String) {
            step();
        } else if (other instanceof Integer) {
            step();
        } else if (value instanceof Long) {
            step();
        }
    }

    void step() {
    }
}
