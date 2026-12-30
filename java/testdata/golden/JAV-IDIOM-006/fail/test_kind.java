// java-kind: test

package com.example;

public class TestKindTest {
    enum Color {
        RED, GREEN, BLUE
    }

    @Test
    void stepsForEachColor() {
        Color color = Color.RED;
        switch (color) {
            case RED -> step();
            case GREEN -> step();
            case BLUE -> step();
            default -> step();
        }
    }

    void step() {
    }
}
