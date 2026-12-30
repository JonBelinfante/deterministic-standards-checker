// java-kind: library

package com.example;

public class WaitBeforeLoop {
    private final Object lock = new Object();

    void block(boolean ready) throws InterruptedException {
        lock.wait();
        while (!ready) {
            ready = poll();
        }
    }

    private boolean poll() {
        return true;
    }
}
