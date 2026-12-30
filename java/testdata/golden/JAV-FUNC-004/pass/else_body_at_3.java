// java-kind: library

package com.example;

public class ElseBodyAt3 {
    void run(int n) {
        if (n > 0) {
            step();
        } else {
            step();
            if (n > 1) {
                if (n > 2) {
                    step();
                }
            }
        }
    }

    void step() {
    }
}
