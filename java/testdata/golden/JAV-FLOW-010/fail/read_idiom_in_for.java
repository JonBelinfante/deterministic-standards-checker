// java-kind: library

package com.example;

public abstract class ReadIdiomInFor {
    abstract String next();

    abstract void step();

    void run() {
        String line;
        for (; (line = next()) != null;) {
            step();
        }
    }
}
