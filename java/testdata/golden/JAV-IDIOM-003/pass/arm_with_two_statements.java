// java-kind: library

package com.example;

public class ArmWithTwoStatements {
    String name(int code) {
        String label;
        switch (code) {
            case 1 -> {
                label = "one";
                step();
            }
            default -> label = "many";
        }
        return label;
    }

    void step() {
    }
}
