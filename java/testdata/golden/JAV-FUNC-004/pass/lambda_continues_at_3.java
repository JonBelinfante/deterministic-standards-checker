// java-kind: library

package com.example;

public class LambdaContinuesAt3 {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                Runnable task = () -> {
                    if (n > 2) {
                        step();
                    }
                };
                task.run();
            }
        }
    }

    void step() {
    }
}
