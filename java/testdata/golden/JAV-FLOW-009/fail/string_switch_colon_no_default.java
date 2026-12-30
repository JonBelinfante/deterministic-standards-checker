// java-kind: library

package com.example;

public class StringSwitchColonNoDefault {
    void run(String mode) {
        switch (mode) {
            case "fast":
                step();
                break;
            case "slow":
                step();
                break;
        }
    }

    void step() {
    }
}
