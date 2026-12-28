// java-kind: library

package com.example;

public class LoopInLambda {
    private final Object lock = new Object();
    private boolean ready;

    void start() {
        Runnable task = () -> {
            try {
                while (!ready) {
                    lock.wait();
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        };
        task.run();
    }
}
