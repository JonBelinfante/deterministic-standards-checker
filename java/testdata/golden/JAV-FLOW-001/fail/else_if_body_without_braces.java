// java-kind: library

package com.example;

public class ElseIfBodyWithoutBraces {
    void run(int n) {
        if (n == 1) {
            step();
        } else if (n == 2)
            step();
    }

    void step() {
    }
}
