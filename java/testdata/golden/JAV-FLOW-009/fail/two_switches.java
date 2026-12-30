// java-kind: library

package com.example;

public class TwoSwitches {
    void run(String mode) {
        switch (mode) {
            case "fast" -> step();
        }
        switch (mode) {
            case "slow" -> step();
        }
    }

    void step() {
    }
}
