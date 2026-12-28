// java-kind: library

package com.example;

public abstract class NestedAssignmentInIf {
    abstract String next();

    abstract void step();

    void run() {
        String first;
        String second;
        if ((first = (second = next())) != null) {
            step();
        }
    }
}
