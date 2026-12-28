// java-kind: library

package com.example;

public class WaitTimeoutNanos {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        synchronized (lock) {
            lock.wait(500, 10);
        }
    }
}
