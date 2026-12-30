// java-kind: library

package com.example;

public class ElseIfChainAt3 {
    void run(int n) {
        if (n > 0) {
            step();
        } else if (n > 1) {
            step();
        } else if (n > 2) {
            if (n > 3) {
                if (n > 4) {
                    step();
                }
            }
        }
    }

    void step() {
    }
}
