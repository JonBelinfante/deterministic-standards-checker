// java-kind: library

package com.example;

public class LoopInOtherMethod {
    private final Object lock = new Object();
    private boolean running;

    void spin() {
        while (running) {
        }
    }

    void block() throws InterruptedException {
        lock.wait();
    }
}
