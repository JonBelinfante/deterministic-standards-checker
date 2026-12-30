// java-kind: library

package com.example;

public class Rethrown {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            throw new IllegalStateException("failed", e);
        }
    }

    private void work() {
    }
}
