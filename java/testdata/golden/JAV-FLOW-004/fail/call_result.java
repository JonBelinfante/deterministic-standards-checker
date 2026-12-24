// java-kind: library

package com.example;

public class CallResult {
    void run() {
        if (isDone() == true) {
            step();
        }
    }

    boolean isDone() {
        return false;
    }

    void step() {
    }
}
