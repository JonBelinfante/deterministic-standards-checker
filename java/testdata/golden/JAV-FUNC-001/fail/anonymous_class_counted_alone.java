// java-kind: library

package com.example;

public class AnonymousClassCountedAlone {
    void run(int n) {
        Runnable task = new Runnable() {
            public void run() {
                if (n == 1) {
                    step();
                }
                if (n == 2) {
                    step();
                }
                if (n == 3) {
                    step();
                }
                if (n == 4) {
                    step();
                }
                if (n == 5) {
                    step();
                }
                if (n == 6) {
                    step();
                }
                if (n == 7) {
                    step();
                }
                if (n == 8) {
                    step();
                }
            }
        };
        if (n == 1) {
            task.run();
        }
        if (n == 2) {
            task.run();
        }
    }

    void step() {
    }
}
