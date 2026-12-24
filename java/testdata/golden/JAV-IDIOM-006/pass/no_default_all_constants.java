// java-kind: library

package com.example;

public class NoDefaultAllConstants {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case RED -> step();
            case GREEN -> step();
            case BLUE -> step();
        }
    }

    void step() {
    }
}
