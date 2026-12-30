// java-kind: library

package com.example;

public class ParenthesisedLiteral {
    void run(boolean done) {
        if (done == (true)) {
            step();
        }
        if ((false) != done) {
            step();
        }
    }

    void step() {
    }
}
