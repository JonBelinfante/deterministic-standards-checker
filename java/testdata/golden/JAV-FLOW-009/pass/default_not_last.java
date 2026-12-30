// java-kind: library

package com.example;

public class DefaultNotLast {
    void run(String mode) {
        switch (mode) {
            default -> step();
            case "fast" -> step();
            case "slow" -> step();
        }
        switch (mode) {
            case "fast" -> step();
            default -> step();
            case "slow" -> step();
        }
    }

    void step() {
    }
}
