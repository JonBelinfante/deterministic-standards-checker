// java-kind: test

package com.example;

public class OtherThreadMethodsTest {
    public void run(Runnable task) throws InterruptedException {
        Thread.yield();
        Thread.onSpinWait();
        Thread.currentThread().interrupt();
        boolean flag = Thread.interrupted();
        Thread worker = new Thread(task);
        worker.join(100);
    }
}
