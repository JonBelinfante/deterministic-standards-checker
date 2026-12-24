// java-kind: library

package com.example;

public class MixedOrder {
    void run(int code) {
        if (code == 1) {
            step();
        } else if (2 == code) {
            step();
        } else if (code == 3) {
            step();
        } else if (4 == code) {
            step();
        }
    }

    void step() {
    }
}
