// java-kind: library

package com.example;

public abstract class ReadIdiomInDoWhile {
    abstract String next();

    abstract int read();

    abstract void step();

    void run() {
        String line;
        int count;
        do {
            step();
        } while ((line = next()) != null);
        do {
            step();
        } while ((count = read()) > 0);
    }
}
