// java-kind: library

package com.example;

public abstract class ReadIdiomMinusLiteral {
    abstract int read();

    abstract void step();

    void run(int total) {
        int count;
        while ((count = read()) != -1) {
            step();
        }
        while (-1 != (count = read())) {
            step();
        }
        while ((count = read()) > -1 && total < -5) {
            step();
        }
    }
}
