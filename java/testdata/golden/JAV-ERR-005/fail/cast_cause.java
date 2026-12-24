// java-kind: library

package com.example;

public class CastCause {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed", (Throwable) e);
        }
    }

    private void work() {
    }
}
