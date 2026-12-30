// java-kind: library

package com.example;

public class LocalInterfaceCountedAlone {
    void run(int n) {
        interface Checker {
            default void check(int value) {
                if (value == 1) {
                    tally();
                }
                if (value == 2) {
                    tally();
                }
                if (value == 3) {
                    tally();
                }
                if (value == 4) {
                    tally();
                }
                if (value == 5) {
                    tally();
                }
                if (value == 6) {
                    tally();
                }
                if (value == 7) {
                    tally();
                }
                if (value == 8) {
                    tally();
                }
            }
        }
        if (n == 1) {
            step();
        }
        if (n == 2) {
            step();
        }
    }

    void step() {
    }

    static void tally() {
    }
}
