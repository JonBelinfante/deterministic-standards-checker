// java-kind: library

package com.example;

public abstract class AssignmentInDoWhile {
    abstract boolean check();

    abstract void step();

    void run(boolean ready) {
        do {
            step();
        } while (ready = check());
    }
}
