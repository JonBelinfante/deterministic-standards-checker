// java-kind: library

package com.example;

public class ParenthesisedValue {
    void run(boolean done) {
        if ((done) == true) {
            step();
        }
        if ((isDone()) == true) {
            step();
        }
    }

    boolean isDone() {
        return false;
    }

    void step() {
    }
}
