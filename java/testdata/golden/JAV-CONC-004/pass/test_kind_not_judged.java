// java-kind: test

package com.example;

public class TestKindNotJudgedTest {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        synchronized (lock) {
            lock.wait();
        }
    }
}
