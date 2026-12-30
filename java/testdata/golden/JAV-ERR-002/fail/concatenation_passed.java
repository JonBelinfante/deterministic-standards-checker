// java-kind: library

package com.example;

public class ConcatenationPassed {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed: " + e);
        }
    }

    private void work() {
    }
}
