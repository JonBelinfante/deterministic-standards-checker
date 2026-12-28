// java-kind: library

package com.example;

public class ForInsideWhile {
    private final Object lock = new Object();
    private boolean ready;

    void block() throws InterruptedException {
        while (!ready) {
            for (int i = 0; i < 3; i++) {
                lock.wait();
            }
        }
    }
}
