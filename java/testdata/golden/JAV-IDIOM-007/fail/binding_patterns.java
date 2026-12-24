// java-kind: library

package com.example;

public class BindingPatterns {
    void run(Object value) {
        if (value instanceof String text) {
            step();
        } else if (value instanceof Integer number) {
            step();
        } else if (value instanceof Long big) {
            step();
        }
    }

    void step() {
    }
}
