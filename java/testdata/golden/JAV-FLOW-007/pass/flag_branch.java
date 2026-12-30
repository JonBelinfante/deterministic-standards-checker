// java-kind: library

package com.example;

public class FlagBranch {
    void run(int code, boolean flag) {
        if (code == 1) {
            step();
        } else if (code == 2) {
            step();
        } else if (flag) {
            step();
        } else if (code == 3) {
            step();
        } else if (code == 4) {
            step();
        }
    }

    void step() {
    }
}
