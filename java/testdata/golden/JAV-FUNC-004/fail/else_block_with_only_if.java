// java-kind: library

package com.example;

public class ElseBlockWithOnlyIf {
    void run(int n) {
        if (n > 0) {
            step();
        } else {
            if (n > 1) {
                if (n > 2) {
                    if (n > 3) {
                        step();
                    }
                }
            }
        }
    }

    void step() {
    }
}
