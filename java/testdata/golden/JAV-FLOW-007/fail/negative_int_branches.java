// java-kind: library

package com.example;

public class NegativeIntBranches {
    void run(int code) {
        if (code == -1) {
            step();
        } else if (code == -2) {
            step();
        } else if (-3 == code) {
            step();
        } else if (code == -4) {
            step();
        }
    }

    void step() {
    }
}
