// java-kind: library

package com.example;

public class FinalModifier {
    public void run() {
        try {
            work();
        } catch (final Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
