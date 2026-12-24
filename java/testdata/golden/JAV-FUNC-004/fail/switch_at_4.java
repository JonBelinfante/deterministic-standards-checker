// java-kind: library

package com.example;

public class SwitchAt4 {
    void run(int n) {
        switch (n) {
            case 1 -> {
                if (n > 0) {
                    if (n > 1) {
                        if (n > 2) {
                            step();
                        }
                    }
                }
            }
            default -> step();
        }
    }

    void step() {
    }
}
