// java-kind: library

package com.example;

public class CaseListAt9 {
    void run(int n) {
        switch (n) {
            case 1, 2, 3 -> step();
            case 4, 5 -> step();
            default -> step();
        }
        if (n == 6) {
            step();
        }
        if (n == 7) {
            step();
        }
        if (n == 8) {
            step();
        }
        if (n == 9) {
            step();
        }
        if (n == 10) {
            step();
        }
    }

    void step() {
    }
}
