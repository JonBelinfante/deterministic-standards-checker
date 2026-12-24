// java-kind: library

package com.example;

public class LambdaEndsWithReturn {
    void run() {
        Runnable task = () -> {
            step();
            return;
        };
        task.run();
    }

    void step() {
    }
}
