// java-kind: library

package com.example;

public class GroupedLabels {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case RED, GREEN -> step();
            case BLUE -> step();
            default -> step();
        }
    }

    void step() {
    }
}
