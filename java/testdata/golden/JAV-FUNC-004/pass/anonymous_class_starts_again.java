// java-kind: library

package com.example;

public class AnonymousClassStartsAgain {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                Runnable task = new Runnable() {
                    public void run() {
                        if (n > 2) {
                            if (n > 3) {
                                if (n > 4) {
                                    step();
                                }
                            }
                        }
                    }
                };
                task.run();
            }
        }
    }

    void step() {
    }
}
