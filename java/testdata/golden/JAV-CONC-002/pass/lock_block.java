// java-kind: library

package com.example;

public class LockBlock {
    private final Object lock = new Object();
    private int count;

    public void increment() {
        synchronized (lock) {
            count++;
        }
    }
}
