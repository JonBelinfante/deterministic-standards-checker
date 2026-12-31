// java-kind: test

package com.example;

public class ShortSleepTest {
    public void run() throws InterruptedException {
        Thread.sleep(0);
        Thread.sleep(1);
        Thread.sleep(50);
        Thread.sleep(100);
        java.lang.Thread.sleep(100);
    }
}
