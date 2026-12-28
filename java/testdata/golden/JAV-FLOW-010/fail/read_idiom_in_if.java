// java-kind: library

package com.example;

public abstract class ReadIdiomInIf {
    abstract int size();

    abstract void step();

    void run(int n) {
        if ((n = size()) > 0) {
            step();
        }
        if (0 < (n = size())) {
            step();
        }
    }
}
