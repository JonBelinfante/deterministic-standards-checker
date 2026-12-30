// java-kind: library

package com.example;

public class LambdaContinuesAt4 {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                Runnable task = () -> {
                    if (n > 2) {
                        if (n > 3) {
                            step();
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
