package com.example;

public class NoKindLine {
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
    }

    void step() {
    }
}
