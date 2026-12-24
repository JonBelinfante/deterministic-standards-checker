// java-kind: library

package com.example;

public class OutsideCatch {
    public void run(boolean bad) {
        try {
            if (bad) {
                throw new RuntimeException("bad");
            }
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed", e);
        }
        if (bad) {
            throw new RuntimeException("still bad");
        }
    }

    private void work() {
    }
}
