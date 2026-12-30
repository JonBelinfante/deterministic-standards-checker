// java-kind: library

package com.example;

public abstract class TargetForms {
    private boolean ready;

    abstract boolean check();

    abstract void step();

    void run(boolean[] flags) {
        if (this.ready = check()) {
            step();
        }
        if (flags[0] = check()) {
            step();
        }
    }
}
