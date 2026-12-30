// java-kind: library

package com.example;

public abstract class WhileWithOr {
    abstract String next();

    abstract void step();

    void run(boolean retry) {
        String first;
        String second;
        while ((first = next()) != null || retry) {
            step();
        }
        while ((first = next()) != null || (second = next()) != null) {
            step();
        }
    }
}
