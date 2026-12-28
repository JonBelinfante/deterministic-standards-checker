// java-kind: test

package com.example;

public class SleepArgumentFormsTest {
    public void run(long delay) throws InterruptedException {
        Thread.sleep(Duration.ofMillis(10));
        Thread.sleep(10, 500);
        Thread.sleep(delay);
    }
}
