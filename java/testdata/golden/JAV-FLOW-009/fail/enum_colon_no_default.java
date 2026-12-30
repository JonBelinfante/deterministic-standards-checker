// java-kind: library

package com.example;

public class EnumColonNoDefault {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case RED:
                step();
                break;
            case GREEN:
                step();
                break;
        }
    }

    void step() {
    }
}
