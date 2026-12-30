// java-kind: test

package com.example;

public class NoSleepTest {
    public void run() throws InterruptedException {
        CountDownLatch latch = new CountDownLatch(1);
        latch.await(5, TimeUnit.SECONDS);
    }
}
