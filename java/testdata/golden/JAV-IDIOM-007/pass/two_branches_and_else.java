// java-kind: library

package com.example;

public class TwoBranchesAndElse {
    void run(Object value) {
        if (value instanceof String) {
            step();
        } else if (value instanceof Integer) {
            step();
        } else {
            step();
        }
    }

    void step() {
    }
}
