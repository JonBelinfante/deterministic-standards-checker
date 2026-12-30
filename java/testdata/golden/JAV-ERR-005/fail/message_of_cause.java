// java-kind: library

package com.example;

public class MessageOfCause {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException(e.getMessage());
        }
    }

    private void work() {
    }
}
