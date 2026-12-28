// java-kind: library

package com.example;

public class QualifiedLabelsNoDefault {
    enum Color {
        RED, GREEN, BLUE
    }

    void run(Color color) {
        switch (color) {
            case Color.RED -> step();
            case Color.GREEN -> step();
        }
    }

    void step() {
    }
}
