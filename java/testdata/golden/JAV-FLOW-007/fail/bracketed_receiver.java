// java-kind: library

package com.example;

public class BracketedReceiver {
    void run(String name) {
        if (name.equals("add")) {
            step();
        } else if (((name).equals("remove"))) {
            step();
        } else if (name.equals("list")) {
            step();
        } else if (name.equals("clear")) {
            step();
        }
    }

    void step() {
    }
}
