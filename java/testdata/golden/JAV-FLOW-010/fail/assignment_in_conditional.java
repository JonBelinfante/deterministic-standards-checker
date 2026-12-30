// java-kind: library

package com.example;

public abstract class AssignmentInConditional {
    abstract boolean check();

    abstract void step();

    int run(boolean ready) {
        return (ready = check()) ? 1 : 2;
    }
}
