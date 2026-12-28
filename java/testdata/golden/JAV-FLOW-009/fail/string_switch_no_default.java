// java-kind: library

package com.example;

public class StringSwitchNoDefault {
    void run(String mode) {
        switch (mode) {
            case "fast" -> step();
            case "slow" -> step();
        }
    }

    void step() {
    }
}
