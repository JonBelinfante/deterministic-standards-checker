// java-kind: library

package com.example;

public class ColonForm {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case RED:
                step();
                break;
            case GREEN:
            case BLUE:
                step();
                break;
            default:
                step();
        }
    }

    void step() {
    }
}
