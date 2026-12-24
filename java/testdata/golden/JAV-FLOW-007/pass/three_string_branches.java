// java-kind: library

package com.example;

public class ThreeStringBranches {
    void run(String name) {
        if (name.equals("add")) {
            step();
        } else if (name.equals("remove")) {
            step();
        } else if (name.equals("list")) {
            step();
        }
    }

    void step() {
    }
}
