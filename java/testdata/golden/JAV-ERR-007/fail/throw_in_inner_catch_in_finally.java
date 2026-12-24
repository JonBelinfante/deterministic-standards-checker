// java-kind: library

package com.example;

public class ThrowInInnerCatchInFinally {
    public void run() {
        try {
            work();
        } finally {
            try {
                cleanup();
            } catch (IllegalStateException e) {
                throw new IllegalArgumentException("failed", e);
            }
        }
    }

    private void work() {
    }

    private void cleanup() {
    }
}
