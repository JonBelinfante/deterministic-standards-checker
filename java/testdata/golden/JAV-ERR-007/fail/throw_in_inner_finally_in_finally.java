// java-kind: library

package com.example;

public class ThrowInInnerFinallyInFinally {
    public void run() {
        try {
            work();
        } finally {
            try {
                cleanup();
            } catch (IllegalStateException e) {
                cleanup();
            } finally {
                throw new IllegalStateException("failed");
            }
        }
    }

    private void work() {
    }

    private void cleanup() {
    }
}
