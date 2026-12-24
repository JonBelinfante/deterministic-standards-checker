// java-kind: library

package com.example;

public class EnumMissingConstant {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case RED -> step();
            case GREEN -> step();
            default -> step();
        }
    }

    void step() {
    }
}
