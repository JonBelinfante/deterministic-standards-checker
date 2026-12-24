// java-kind: library

package com.example;

public class IntSwitchWithDefault {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(int code) {
        switch (code) {
            case 1 -> step();
            case 2 -> step();
            default -> step();
        }
    }

    void step() {
    }
}
