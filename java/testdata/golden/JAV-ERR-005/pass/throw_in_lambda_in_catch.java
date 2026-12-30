// java-kind: library

package com.example;

public class ThrowInLambdaInCatch {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            Runnable task = () -> {
                throw new RuntimeException("failed");
            };
            task.run();
        }
    }

    private void work() {
    }
}
