// java-kind: library

package com.example;

public class SiblingNests {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                if (n > 2) {
                    step();
                }
            }
        }
        for (int index = 0; index < n; index++) {
            while (n > 1) {
                if (n > 2) {
                    step();
                }
            }
        }
    }

    void step() {
    }
}
