// java-kind: library

package com.example;

public class Nesting3 {
    void run(int n) {
        if (n > 0) {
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
