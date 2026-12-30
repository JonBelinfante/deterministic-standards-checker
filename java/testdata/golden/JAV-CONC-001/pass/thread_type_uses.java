// java-kind: library

package com.example;

public class ThreadTypeUses {
    private Thread owner;

    public Thread owner() {
        return owner;
    }

    public void pause(Thread other) throws InterruptedException {
        owner = Thread.currentThread();
        other.join();
        Thread.sleep(10);
    }
}
