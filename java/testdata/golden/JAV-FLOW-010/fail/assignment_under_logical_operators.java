// java-kind: library

package com.example;

public abstract class AssignmentUnderLogicalOperators {
    abstract boolean check();

    abstract void step();

    void run(boolean ready, boolean other) {
        if (ready && (other = check())) {
            step();
        }
        if (ready || (other = check())) {
            step();
        }
    }
}
