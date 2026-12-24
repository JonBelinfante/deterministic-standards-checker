// java-kind: library

package com.example;

public class ArmNotAssignment {
    String name(int code) {
        String label = "";
        switch (code) {
            case 1 -> label = "one";
            case 2 -> step();
            default -> label = "many";
        }
        return label;
    }

    void step() {
    }
}
