// java-kind: library

package com.example;

public abstract class ParenthesisedAssignmentInWhile {
    abstract boolean check();

    abstract void step();

    void run(boolean ready) {
        while ((ready = check())) {
            step();
        }
    }
}
