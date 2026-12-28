// java-kind: library

package com.example;

public class WaitAfterLoop {
    private final Object lock = new Object();

    void block(boolean ready) throws InterruptedException {
        while (!ready) {
            ready = poll();
        }
        lock.wait();
    }

    private boolean poll() {
        return true;
    }
}
