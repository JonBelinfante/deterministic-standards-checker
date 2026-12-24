// java-kind: library

package com.example;

public class DoAt3 {
    void run(int n) {
        do {
            if (n > 1) {
                if (n > 2) {
                    step();
                }
            }
        } while (n > 0);
    }

    void step() {
    }
}
