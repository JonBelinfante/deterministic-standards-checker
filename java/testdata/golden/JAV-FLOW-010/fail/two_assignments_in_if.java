// java-kind: library

package com.example;

public abstract class TwoAssignmentsInIf {
    abstract String next();

    abstract void step();

    void run() {
        String first;
        String second;
        if ((first = next()) != null && (second = next()) != null) {
            step();
        }
    }
}
