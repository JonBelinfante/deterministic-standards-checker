// java-kind: test

package com.example;

public class TestKindTest {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed");
        }
    }

    private void work() {
    }
}
