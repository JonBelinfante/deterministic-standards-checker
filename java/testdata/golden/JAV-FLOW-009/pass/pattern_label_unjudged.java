// java-kind: library

package com.example;

public class PatternLabelUnjudged {
    sealed interface Shape permits Circle, Square {
    }

    record Circle() implements Shape {
    }

    record Square() implements Shape {
    }

    void run(Shape shape) {
        switch (shape) {
            case Circle circle -> step();
            case Square square -> step();
        }
    }

    void step() {
    }
}
