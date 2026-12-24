// java-kind: application

package com.example;

public class ApplicationKind {
    enum Color {
        RED, GREEN, BLUE
    }

    public static void main(String[] args) {
        Color color = Color.RED;
        switch (color) {
            case RED -> step();
            case GREEN -> step();
            case BLUE -> step();
            default -> step();
        }
    }

    static void step() {
    }
}
