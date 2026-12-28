// java-kind: library

package com.example;

public abstract class ReadIdiomDoubleParentheses {
    abstract String next();

    abstract int read();

    abstract void step();

    void run() {
        String line;
        int count;
        while (((count = read())) > 0) {
            step();
        }
        while ((((line = next()))) != null) {
            step();
        }
    }
}
