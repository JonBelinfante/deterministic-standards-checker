// java-kind: library

package com.example;

public class TwoChains {
    void run(Object value, Object other) {
        if (value instanceof String) {
            step();
        } else if (value instanceof Integer) {
            step();
        } else if (value instanceof Long) {
            step();
        }
        if (other instanceof String) {
            step();
        } else if (other instanceof Integer) {
            step();
        } else if (other instanceof Long) {
            step();
        }
    }

    void step() {
    }
}
