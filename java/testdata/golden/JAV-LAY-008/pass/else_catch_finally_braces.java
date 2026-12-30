// java-kind: library

package com.example;

public class ElseCatchFinallyBraces {
    void run() {
        if (ready) {
            go();
        } else if (waiting) {
            stop();
        } else {
            halt();
        }
        try {
            go();
        } catch (Exception error) {
            stop();
        } finally {
            halt();
        }
    }
}
