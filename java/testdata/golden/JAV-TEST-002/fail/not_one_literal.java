// java-kind: test

package com.example;

public class NotOneLiteralTest {
    private static final int PAUSE = 50;

    public void run() throws InterruptedException {
        Thread.sleep(50, 0);
        Thread.sleep(PAUSE);
        Thread.sleep(25 + 25);
        Thread.sleep(-1);
        Thread.sleep((long) 50);
    }
}
