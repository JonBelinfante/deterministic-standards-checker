// java-kind: library

package com.example;

public class AssignmentOfLiteral {
    private boolean done;

    void run() {
        boolean ready = false;
        done = true;
        if (ready) {
            done = false;
        }
    }
}
