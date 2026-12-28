// java-kind: test

package com.example;

public class TestKindTest {
    @Test
    void stepsOnce() {
        String mode = "fast";
        switch (mode) {
            case "fast" -> step();
        }
    }

    void step() {
    }
}
