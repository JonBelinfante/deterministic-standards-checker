// java-kind: library

package com.example;

public class GroupedLabelsMissingConstant {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case RED, GREEN -> step();
        }
    }

    void step() {
    }
}
