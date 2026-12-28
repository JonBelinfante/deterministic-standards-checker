// java-kind: library

package com.example;

public abstract class AssignmentInParentheses {
    abstract boolean check();

    abstract void step();

    void run(boolean ready) {
        if (((ready = check()))) {
            step();
        }
    }
}
