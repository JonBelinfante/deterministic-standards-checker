// java-kind: library

package com.example;

public class WaitInIf {
    private final Object lock = new Object();

    void block(boolean ready) throws InterruptedException {
        if (!ready) {
            lock.wait();
        }
    }
}
