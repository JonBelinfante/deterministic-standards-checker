// java-kind: library

package com.example;

public class SimilarNames {
    private final Object lock = new Object();

    void run(Process process) throws InterruptedException {
        lock.await();
        lock.waitFor(100);
        lock.notify();
        lock.notifyAll();
        process.waitFor();
        Thread.sleep(10);
        Thread.currentThread().join();
    }
}
