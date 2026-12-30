// java-kind: library

package com.example;

public class WrappedCause {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed", wrap(e));
        }
    }

    private Throwable wrap(Throwable cause) {
        return cause;
    }

    private void work() {
    }
}
