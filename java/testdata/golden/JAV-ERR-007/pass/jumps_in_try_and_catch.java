// java-kind: library

package com.example;

public class JumpsInTryAndCatch {
    public int run() {
        try {
            return work();
        } catch (IllegalStateException e) {
            throw new IllegalArgumentException("failed", e);
        } finally {
            cleanup();
        }
    }

    public void loop() {
        for (int i = 0; i < 3; i++) {
            try {
                if (i == 1) {
                    continue;
                }
                work();
            } catch (IllegalStateException e) {
                break;
            } finally {
                cleanup();
            }
        }
    }

    private int work() {
        return 1;
    }

    private void cleanup() {
    }
}
