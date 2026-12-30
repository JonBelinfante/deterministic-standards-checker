// java-kind: library

package com.example;

public class NestedInLoop {
    private final Object lock = new Object();
    private boolean ready;
    private boolean flag;

    void block() {
        while (!ready) {
            if (flag) {
                synchronized (lock) {
                    try {
                        lock.wait();
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                    }
                }
            }
        }
    }
}
