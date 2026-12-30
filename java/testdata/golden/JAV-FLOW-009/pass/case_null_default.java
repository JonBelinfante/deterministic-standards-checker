// java-kind: library

package com.example;

public class CaseNullDefault {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(String mode, Color color) {
        switch (mode) {
            case "fast" -> step();
            case null, default -> step();
        }
        switch (color) {
            case RED -> step();
            case null, default -> step();
        }
    }

    void step() {
    }
}
