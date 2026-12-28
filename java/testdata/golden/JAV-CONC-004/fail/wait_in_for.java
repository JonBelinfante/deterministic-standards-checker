// java-kind: library

package com.example;

public class WaitInFor {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        for (int i = 0; i < 3; i++) {
            lock.wait();
        }
    }
}
