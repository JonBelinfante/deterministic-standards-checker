// java-kind: library

package com.example;

public class LiteralFirstString {
    void run(String name) {
        if ("add".equals(name)) {
            step();
        } else if ("remove".equals(name)) {
            step();
        } else if ("list".equals(name)) {
            step();
        } else if ("clear".equals(name)) {
            step();
        }
    }

    void step() {
    }
}
