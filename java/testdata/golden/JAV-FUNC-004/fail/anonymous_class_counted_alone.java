// java-kind: library

package com.example;

public class AnonymousClassCountedAlone {
    void run(int n) {
        Runnable task = new Runnable() {
            public void run() {
                if (n > 1) {
                    if (n > 2) {
                        if (n > 3) {
                            if (n > 4) {
                                step();
                            }
                        }
                    }
                }
            }
        };
        task.run();
    }

    void step() {
    }
}
