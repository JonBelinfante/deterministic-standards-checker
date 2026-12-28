// java-kind: library

package com.example;

public class NotParsed {
    void run(boolean ready) {
        if (ready = check()) {
            step();
        }
    }

    boolean check() {
        return true;
    }

    int step() {
        return 1
    }
}
