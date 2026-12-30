// java-kind: test

package com.example;

public class OtherReceiversLongTest {
    private Thread[] threads;

    private Napper clock;

    public void run() throws InterruptedException {
        com.example.concurrent.Thread.sleep(500);
        Foo.Thread.sleep(500);
        lang.Thread.sleep(500);
        threads[0].sleep(500);
        clock.sleep(500);
        this.sleep(500);
        sleep(500);
    }

    private void sleep(long millis) {
    }
}
