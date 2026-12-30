// java-kind: library

package com.example;

public class NestedSwitchDefaultInside {
    void run(String mode, String size) {
        switch (mode) {
            case "fast" -> {
                switch (size) {
                    case "big" -> step();
                    default -> step();
                }
            }
            case "slow" -> step();
        }
    }

    void step() {
    }
}
