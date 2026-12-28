// java-kind: test

package com.example;

public class OtherSleepsTest {
    private Clock clock;

    public void run() throws InterruptedException {
        TimeUnit.MILLISECONDS.sleep(5);
        clock.sleep(1);
        this.sleep(2);
        sleep(3);
    }

    private void sleep(long millis) {
    }
}
