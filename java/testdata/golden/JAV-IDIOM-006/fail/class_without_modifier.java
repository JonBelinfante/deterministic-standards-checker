// java-kind: library

package com.example;

public class ClassWithoutModifier {
    enum Color {
        RED, GREEN, BLUE
    }

    class Helper {
    }

    void run(Color color) {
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
