// java-kind: library

package com.example;

public class FlagInCompoundCondition {
    private boolean ready;

    void render(boolean compact) {
        if (compact && ready) {
            step();
        }
        while (compact == true) {
            step();
        }
        if (check(compact)) {
            step();
        }
    }

    boolean check(boolean value) {
        return value;
    }

    void step() {
    }
}
