// java-kind: library

package com.example;

public class FinalTryWithReturn {
    void run() {
        try {
            step();
            return;
        } finally {
            step();
        }
    }

    void step() {
    }
}
