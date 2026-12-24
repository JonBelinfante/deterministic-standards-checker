// java-kind: library

package com.example;

public class NestedBracketBodyStart {
    void run(boolean ready, int x) {
        if (ready) (find(x)).run();
    }

    Runnable find(int x) {
        return this::step;
    }

    void step() {
    }
}
