// java-kind: test

package com.example;

public class ArrayElementReceiverTest {
    private Thread[] threads;

    public void run() throws InterruptedException {
        threads[0].sleep(1);
    }
}
