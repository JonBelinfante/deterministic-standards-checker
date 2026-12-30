// java-kind: library

package com.example;

public class MultiCatch {
    public void run() {
        try {
            work();
        } catch (IllegalStateException | IllegalArgumentException e) {
            throw new RuntimeException("failed");
        }
    }

    private void work() {
    }
}
