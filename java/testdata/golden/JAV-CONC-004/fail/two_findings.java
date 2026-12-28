// java-kind: library

package com.example;

public class TwoFindings {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        synchronized (lock) {
            lock.wait();
            lock.wait(10);
        }
    }
}
