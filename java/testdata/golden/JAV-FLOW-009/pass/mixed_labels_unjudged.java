// java-kind: library

package com.example;

public class MixedLabelsUnjudged {
    static final String SLOW = "slow";

    void run(String mode) {
        switch (mode) {
            case "fast" -> step();
            case SLOW -> step();
        }
    }

    void step() {
    }
}
