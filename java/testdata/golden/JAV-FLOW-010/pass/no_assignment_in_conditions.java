// java-kind: library

package com.example;

public abstract class NoAssignmentInConditions {
    abstract boolean check();

    abstract void step();

    int run(boolean ready, int count, Object value) {
        if (ready == check()) {
            step();
        }
        while (count <= 3) {
            step();
        }
        do {
            step();
        } while (ready != check());
        for (int i = 0; i < count; i++) {
            step();
        }
        if (value instanceof String text) {
            step();
        }
        return count >= 2 ? 1 : 2;
    }
}
