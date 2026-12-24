// java-kind: library

package com.example;

public class ThrowOnlyInLambda {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            Runnable task = () -> {
                throw new IllegalStateException("failed");
            };
            task.run();
        }
    }

    private void work() {
    }
}
