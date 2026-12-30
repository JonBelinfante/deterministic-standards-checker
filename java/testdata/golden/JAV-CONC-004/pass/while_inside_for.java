// java-kind: library

package com.example;

public class WhileInsideFor {
    private final Object lock = new Object();
    private boolean ready;

    void block() throws InterruptedException {
        for (int i = 0; i < 3; i++) {
            while (!ready) {
                lock.wait();
            }
        }
    }
}
