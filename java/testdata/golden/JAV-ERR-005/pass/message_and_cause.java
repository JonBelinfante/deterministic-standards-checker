// java-kind: library

package com.example;

public class MessageAndCause {
    public void run() {
        try {
            work();
        } catch (IllegalStateException cause) {
            throw new RuntimeException("failed", cause);
        }
    }

    private void work() {
    }
}
