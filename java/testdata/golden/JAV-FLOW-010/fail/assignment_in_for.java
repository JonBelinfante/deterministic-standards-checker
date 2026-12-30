// java-kind: library

package com.example;

public abstract class AssignmentInFor {
    abstract boolean check();

    abstract void step();

    void run(boolean ready) {
        for (int i = 0; ready = check(); i++) {
            step();
        }
    }
}
