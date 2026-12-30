// java-kind: library

package com.example;

public class QualifiedName {
    private Object value;

    void run() {
        if (this.value instanceof String) {
            step();
        } else if (this.value instanceof Integer) {
            step();
        } else if (this.value instanceof Long) {
            step();
        }
    }

    void step() {
    }
}
