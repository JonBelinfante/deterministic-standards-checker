// java-kind: library

package com.example;

public class WaitMultilineCall {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        getLock()
                .wait();
    }

    private Object getLock() {
        return lock;
    }
}
