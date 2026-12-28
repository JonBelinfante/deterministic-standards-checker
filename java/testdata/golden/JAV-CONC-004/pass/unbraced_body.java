// java-kind: library

package com.example;

public class UnbracedBody {
    private final Object lock = new Object();
    private boolean ready;

    void blockWhile() throws InterruptedException {
        while (!ready) lock.wait();
    }

    void blockDo() throws InterruptedException {
        do lock.wait(); while (!ready);
    }
}
