// java-kind: library

package com.example;

public class VoidFourReturns {
    void run(int n) {
        if (n == 1) {
            step();
            return;
        }
        if (n == 2) {
            step();
            return;
        }
        if (n == 3) {
            step();
            return;
        }
        if (n == 4) {
            step();
            return;
        }
        step();
    }

    void step() {
    }
}
