// java-kind: library

package com.example;

public class WaitFieldReceiver {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        this.lock.wait(100);
    }
}
