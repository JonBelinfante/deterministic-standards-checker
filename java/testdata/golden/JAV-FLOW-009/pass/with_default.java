// java-kind: library

package com.example;

public class WithDefault {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(String mode, Color color) {
        switch (mode) {
            case "fast" -> step();
            default -> step();
        }
        switch (color) {
            case RED -> step();
            default -> step();
        }
        switch (mode) {
            case "fast":
                step();
                break;
            default:
                step();
                break;
        }
    }

    void step() {
    }
}
