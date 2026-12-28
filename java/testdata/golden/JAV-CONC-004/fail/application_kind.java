// java-kind: application

package com.example;

public class ApplicationKind {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        synchronized (lock) {
            lock.wait();
        }
    }
}
