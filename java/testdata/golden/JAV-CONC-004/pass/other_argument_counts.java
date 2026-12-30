// java-kind: library

package com.example;

public class OtherArgumentCounts {
    private final Object lock = new Object();

    void wait(int first, int second, int third) {
    }

    void run() throws InterruptedException {
        wait(1, 2, 3);
        lock.wait(1, 2, 3, 4);
    }
}
