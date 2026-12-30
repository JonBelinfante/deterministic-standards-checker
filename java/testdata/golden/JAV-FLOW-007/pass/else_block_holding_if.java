// java-kind: library

package com.example;

public class ElseBlockHoldingIf {
    void run(int code) {
        if (code == 1) {
            step();
        } else {
            if (code == 2) {
                step();
            } else if (code == 3) {
                step();
            } else if (code == 4) {
                step();
            }
        }
    }

    void step() {
    }
}
