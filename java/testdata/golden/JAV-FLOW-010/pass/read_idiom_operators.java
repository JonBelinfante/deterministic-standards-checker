// java-kind: library

package com.example;

public abstract class ReadIdiomOperators {
    abstract int read();

    abstract void step();

    void run() {
        int count;
        while ((count = read()) == 0) {
            step();
        }
        while ((count = read()) != 0) {
            step();
        }
        while ((count = read()) < 3) {
            step();
        }
        while ((count = read()) <= 3) {
            step();
        }
        while ((count = read()) > 3) {
            step();
        }
        while ((count = read()) >= 3) {
            step();
        }
    }
}
