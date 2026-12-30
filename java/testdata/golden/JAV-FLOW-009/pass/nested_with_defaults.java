// java-kind: library

package com.example;

public class NestedWithDefaults {
    void run(String mode, String size) {
        switch (mode) {
            case "fast" -> {
                switch (size) {
                    case "big" -> step();
                    default -> step();
                }
            }
            default -> step();
        }
    }

    void step() {
    }
}
