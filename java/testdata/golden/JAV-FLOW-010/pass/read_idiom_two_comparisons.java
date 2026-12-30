// java-kind: library

package com.example;

public abstract class ReadIdiomTwoComparisons {
    abstract String next();

    abstract void step();

    void run(int total, int limit) {
        String first;
        String second;
        while ((first = next()) != null && (second = next()) != null) {
            step();
        }
        while ((first = next()) != null && (second = next()) != null && total < limit) {
            step();
        }
    }
}
