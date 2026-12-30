// java-kind: test

package com.example;

public class DeclaredThreadTest {
    public void run() {
        Thread.sleep(100);
    }

    private static final class Thread {
        static void sleep(long millis) {
        }
    }
}
