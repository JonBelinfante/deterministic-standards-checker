// java-kind: library

package com.example;

public class StartsWithBranches {
    void run(String name) {
        if (name.startsWith("a")) {
            step();
        } else if (name.startsWith("b")) {
            step();
        } else if (name.startsWith("c")) {
            step();
        } else if (name.startsWith("d")) {
            step();
        }
    }

    void step() {
    }
}
