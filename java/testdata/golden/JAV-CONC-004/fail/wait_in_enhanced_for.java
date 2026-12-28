// java-kind: library

package com.example;

public class WaitInEnhancedFor {
    private final Object lock = new Object();

    void block(String[] names) throws InterruptedException {
        for (String name : names) {
            lock.wait();
        }
    }
}
