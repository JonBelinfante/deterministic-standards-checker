// java-kind: library

package com.example;

public abstract class CompoundAssignment {
    abstract boolean check();

    abstract void step();

    void run(int total, int mask) {
        if ((total += mask) > 0) {
            step();
        }
        if ((total >>>= 1) > 0) {
            step();
        }
        if ((mask |= 1) > 0) {
            step();
        }
    }
}
