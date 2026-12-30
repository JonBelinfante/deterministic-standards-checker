// java-kind: library

package com.example;

public class SwitchAt3 {
    void run(int n) {
        switch (n) {
            case 1 -> {
                if (n > 0) {
                    if (n > 1) {
                        step();
                    }
                }
            }
            default -> step();
        }
    }

    void step() {
    }
}
