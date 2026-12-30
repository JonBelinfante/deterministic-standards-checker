// java-kind: library

package com.example;

public class WhileTimeoutNanos {
    private final Object lock = new Object();
    private boolean ready;

    void block() throws InterruptedException {
        synchronized (lock) {
            while (!ready) {
                lock.wait(500, 10);
            }
        }
    }
}
