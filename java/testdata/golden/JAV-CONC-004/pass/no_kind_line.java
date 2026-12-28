package com.example;

public class NoKindLine {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        synchronized (lock) {
            lock.wait();
        }
    }
}
