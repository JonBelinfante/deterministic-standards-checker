// java-kind: library

package com.example;

public class MixedSignBranches {
    void run(int code) {
        if (code == -1) {
            step();
        } else if (code == 0) {
            step();
        } else if (-2 == code) {
            step();
        } else if (code == 1) {
            step();
        }
    }

    void step() {
    }
}
