// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void stepsForEachType() {
        Object value = "text";
        if (value instanceof String) {
            step();
        } else if (value instanceof Integer) {
            step();
        } else if (value instanceof Long) {
            step();
        }
    }

    void step() {
    }
}
