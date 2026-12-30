// java-kind: library

package com.example;

public class AndFlagBranches {
    void run(Object value, boolean ready) {
        if (value instanceof String && ready) {
            step();
        } else if (value instanceof Integer && ready) {
            step();
        } else if (value instanceof Long && ready) {
            step();
        }
    }

    void step() {
    }
}
