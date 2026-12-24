// java-kind: library

package com.example;

public class FlagInAnonymousClass {
    void render(boolean compact) {
        Runnable task = new Runnable() {
            public void run() {
                if (compact) {
                    step();
                }
            }
        };
        task.run();
    }

    void step() {
    }
}
