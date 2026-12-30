// java-kind: library

package com.example;

public class SameLine {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        synchronized (lock) {
            lock.wait(); lock.wait();
        }
    }
}
