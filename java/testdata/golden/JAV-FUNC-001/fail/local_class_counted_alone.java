// java-kind: library

package com.example;

public class LocalClassCountedAlone {
    void run(int n) {
        class Checker {
            void check(int value) {
                if (value == 1) {
                    step();
                }
                if (value == 2) {
                    step();
                }
                if (value == 3) {
                    step();
                }
                if (value == 4) {
                    step();
                }
                if (value == 5) {
                    step();
                }
                if (value == 6) {
                    step();
                }
                if (value == 7) {
                    step();
                }
                if (value == 8) {
                    step();
                }
            }
        }
        if (n == 1) {
            new Checker().check(n);
        }
        if (n == 2) {
            new Checker().check(n);
        }
    }

    void step() {
    }
}
