// java-kind: library

package com.example;

public class ThreeBranchesAndElse {
    void run(Object value) {
        if (value instanceof String) {
            step();
        } else if (value instanceof Integer) {
            step();
        } else if (value instanceof Long) {
            step();
        } else {
            step();
        }
    }

    void step() {
    }
}
