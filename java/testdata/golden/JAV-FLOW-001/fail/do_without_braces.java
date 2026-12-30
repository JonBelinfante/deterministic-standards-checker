// java-kind: library

package com.example;

public class DoWithoutBraces {
    void run(boolean ready) {
        do
            step();
        while (ready);
    }

    void step() {
    }
}
