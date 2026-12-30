// java-kind: library

package com.example;

public class AnonymousClassCountedAlone {
    String describe(int n) {
        Runnable task = new Runnable() {
            public void run() {
                if (n == 1) {
                    return;
                }
                if (n == 2) {
                    return;
                }
                if (n == 3) {
                    return;
                }
                if (n == 4) {
                    return;
                }
                if (n == 5) {
                    return;
                }
                step();
            }
        };
        task.run();
        return "done";
    }

    void step() {
    }
}
