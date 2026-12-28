// java-kind: library

package com.example;

public class WaitInBlockLambda {
    private final Object lock = new Object();
    private boolean running;

    void start() {
        while (running) {
            Runnable task = () -> {
                try {
                    lock.wait();
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            };
            task.run();
        }
    }
}
