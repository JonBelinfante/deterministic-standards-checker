// java-kind: test

package com.example;

public class DeclaredThreadLongTest {
    public void run() {
        Thread.sleep(500);
    }

    private static final class Thread {
        static void sleep(long millis) {
        }
    }
}
