// java-kind: library

package com.example;

public class DoLoop {
    private final Object lock = new Object();
    private boolean ready;

    void block() throws InterruptedException {
        synchronized (lock) {
            do {
                lock.wait();
            } while (!ready);
        }
    }

    void blockTimeout() throws InterruptedException {
        synchronized (lock) {
            do {
                lock.wait(500);
            } while (!ready);
        }
    }

    void blockTimeoutNanos() throws InterruptedException {
        synchronized (lock) {
            do {
                lock.wait(500, 10);
            } while (!ready);
        }
    }
}
