// java-kind: library

package com.example;

public abstract class ReadIdiomAssignmentOnTheRight {
    abstract String next();

    abstract int read();

    abstract void step();

    void run() {
        String line;
        int count;
        while (null != (line = next())) {
            step();
        }
        while (0 < (count = read())) {
            step();
        }
    }
}
