// java-kind: library

package com.example;

public abstract class AssignmentUnderNot {
    abstract boolean check();

    abstract void step();

    void run(boolean ready) {
        if (!(ready = check())) {
            step();
        }
    }
}
