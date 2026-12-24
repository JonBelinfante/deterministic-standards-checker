// java-kind: library

package com.example;

public class TwoSwitches {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case RED -> step();
            case GREEN -> step();
            case BLUE -> step();
            default -> step();
        }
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
