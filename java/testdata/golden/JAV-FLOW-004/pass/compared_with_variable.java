// java-kind: library

package com.example;

public class ComparedWithVariable {
    void run(boolean done, boolean ready) {
        if (done == ready) {
            step();
        }
        if (done != ready) {
            step();
        }
    }

    void step() {
    }
}
