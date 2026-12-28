// java-kind: library

package com.example;

public class WaitNoArguments {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        synchronized (lock) {
            lock.wait();
        }
    }
}
