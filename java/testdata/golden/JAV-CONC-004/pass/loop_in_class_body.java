// java-kind: library

package com.example;

public class LoopInClassBody {
    private final Object lock = new Object();
    private boolean ready;

    void start() {
        Runnable task = new Runnable() {
            @Override
            public void run() {
                try {
                    while (!ready) {
                        lock.wait();
                    }
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                }
            }
        };
        class Waiter {
            void block() throws InterruptedException {
                do {
                    lock.wait(100);
                } while (!ready);
            }
        }
        task.run();
    }
}
