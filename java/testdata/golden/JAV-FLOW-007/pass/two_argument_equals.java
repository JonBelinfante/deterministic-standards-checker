// java-kind: library

package com.example;

public class TwoArgumentEquals {
    void run(Words name) {
        if (name.equals("a", "b")) {
            step();
        } else if (name.equals("c", "d")) {
            step();
        } else if (name.equals("e", "f")) {
            step();
        } else if (name.equals("g", "h")) {
            step();
        }
    }

    void step() {
    }

    interface Words {
        boolean equals(String first, String second);
    }
}
