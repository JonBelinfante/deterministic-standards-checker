// java-kind: library

package com.example;

public class AllConstantsGrouped {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case RED, GREEN -> step();
            case BLUE -> step();
        }
    }

    void step() {
    }
}
