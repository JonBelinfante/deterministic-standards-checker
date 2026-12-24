// java-kind: library

package com.example;

public class ThrowOnlyInOtherCatch {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new IllegalArgumentException("failed", e);
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
