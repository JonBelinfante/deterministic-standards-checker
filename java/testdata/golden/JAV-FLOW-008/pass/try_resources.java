// java-kind: library

package com.example;

public class TryResources {
    void run() throws Exception {
        try (AutoCloseable first = open(); AutoCloseable second = open();) {
            step();
        }
        try (AutoCloseable third = open()) {
            step();
        }
    }

    AutoCloseable open() {
        return null;
    }

    void step() {
    }
}
