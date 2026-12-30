// java-kind: library

package com.example;

public class LastBranchNotLiteral {
    void run(int code, int limit) {
        if (code == 1) {
            step();
        } else if (code == 2) {
            step();
        } else if (code == 3) {
            step();
        } else if (code == limit) {
            step();
        }
    }

    void step() {
    }
}
