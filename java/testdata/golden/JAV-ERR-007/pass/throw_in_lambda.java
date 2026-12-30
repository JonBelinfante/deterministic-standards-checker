// java-kind: library

package com.example;

public class ThrowInLambda {
    public Runnable run() {
        Runnable task = null;
        try {
            work();
        } finally {
            task = () -> {
                throw new IllegalStateException("failed");
            };
        }
        return task;
    }

    private void work() {
    }
}
