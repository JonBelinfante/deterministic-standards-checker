// java-kind: library

package com.example;

public class ThrowCaughtInsideFinally {
    public void run() {
        try {
            work();
        } finally {
            try {
                throw new IllegalStateException("failed");
            } catch (IllegalStateException e) {
                cleanup();
            }
        }
    }

    private void work() {
    }

    private void cleanup() {
    }
}
