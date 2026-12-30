// java-kind: test

package com.example;

public class AnywhereTest {
    static {
        try {
            Thread.sleep(1);
        } catch (InterruptedException e) {
            throw new IllegalStateException(e);
        }
    }

    AnywhereTest() throws InterruptedException {
        Thread.sleep(2);
    }

    void helper() throws InterruptedException {
        Thread.sleep(3);
    }

    void lambda() {
        Callable<Void> nap = () -> {
            Thread.sleep(4);
            return null;
        };
    }

    static class Inner {
        void run() throws InterruptedException {
            Thread.sleep(5);
        }
    }
}
