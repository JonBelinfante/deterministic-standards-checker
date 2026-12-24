// java-kind: library

package com.example;

public class MiddleBranchOtherTest {
    void run(Object value, int count) {
        if (value instanceof String) {
            step();
        } else if (value instanceof Integer) {
            step();
        } else if (count > 0) {
            step();
        } else if (value instanceof Long) {
            step();
        }
    }

    void step() {
    }
}
