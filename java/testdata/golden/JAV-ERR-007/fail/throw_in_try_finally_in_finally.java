// java-kind: library

package com.example;

public class ThrowInTryFinallyInFinally {
    public void run() {
        try {
            work();
        } finally {
            try {
                throw new IllegalStateException("failed");
            } finally {
                cleanup();
            }
        }
    }

    private void work() {
    }

    private void cleanup() {
    }
}
