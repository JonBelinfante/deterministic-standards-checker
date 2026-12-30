// java-kind: library

package com.example;

public class WaitInLocalClass {
    private final Object lock = new Object();
    private boolean running;

    void start() {
        while (running) {
            class Waiter {
                void block() throws InterruptedException {
                    lock.wait();
                }
            }
        }
    }
}
