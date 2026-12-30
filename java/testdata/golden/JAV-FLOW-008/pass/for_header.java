// java-kind: library

package com.example;

public class ForHeader {
    void run() {
        for (;;) {
            break;
        }
        for (int i = 0; i < 3; i++) {
            step();
        }
        for (int j = 0;; j++) {
            break;
        }
    }

    void step() {
    }
}
