// java-kind: library

package com.example;

public class SwitchStatementAt9 {
    void run(int n) {
        switch (n) {
            case 1 -> step();
            case 2 -> step();
            case 3 -> step();
            default -> step();
        }
        if (n == 4) {
            step();
        }
        if (n == 5) {
            step();
        }
        if (n == 6) {
            step();
        }
        if (n == 7) {
            step();
        }
    }

    void step() {
    }
}
