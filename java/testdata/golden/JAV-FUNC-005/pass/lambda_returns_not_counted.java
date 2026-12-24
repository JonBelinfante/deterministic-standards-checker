// java-kind: library

package com.example;

public class LambdaReturnsNotCounted {
    String describe(int n) {
        Runnable task = () -> {
            if (n == 0) {
                return;
            }
            if (n == 5) {
                return;
            }
            step();
        };
        task.run();
        if (n == 1) {
            return "one";
        }
        if (n == 2) {
            return "two";
        }
        if (n == 3) {
            return "three";
        }
        return "many";
    }

    void step() {
    }
}
