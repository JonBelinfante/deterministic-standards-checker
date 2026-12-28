// java-kind: library

package com.example;

public class WaitInAnonymousClass {
    private final Object lock = new Object();
    private boolean running;

    void start() {
        while (running) {
            Runnable task = new Runnable() {
                @Override
                public void run() {
                    try {
                        lock.wait();
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                    }
                }
            };
            task.run();
        }
    }
}
