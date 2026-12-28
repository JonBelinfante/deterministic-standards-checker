// java-kind: library

package com.example;

public abstract class ReadIdiomInWhile {
    abstract String next();

    abstract int read();

    abstract void step();

    void run(int limit) {
        String line;
        int count;
        int total = 0;
        while ((line = next()) != null) {
            step();
        }
        while ((count = read()) > 0) {
            step();
        }
        while ((count = read()) >= 0 && total < limit) {
            step();
        }
    }
}
