// java-kind: library

package com.example;

public class SeparateIfs {
    void run(Object value) {
        if (value instanceof String) {
            step();
        }
        if (value instanceof Integer) {
            step();
        }
        if (value instanceof Long) {
            step();
        }
    }

    void step() {
    }
}
