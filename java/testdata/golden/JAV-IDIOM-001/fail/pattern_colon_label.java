// java-kind: library

package com.example;

public class PatternColonLabel {
    void run(Object value) {
        switch (value) {
            case String text:
                step();
                break;
            default:
                step();
        }
    }

    void step() {
    }
}
