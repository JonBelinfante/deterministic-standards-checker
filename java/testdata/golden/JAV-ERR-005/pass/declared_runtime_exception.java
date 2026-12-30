// java-kind: library

package com.example;

public class DeclaredRuntimeException {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed");
        }
    }

    private void work() {
    }

    private static class RuntimeException extends IllegalStateException {
        RuntimeException(String message) {
            super(message);
        }
    }
}
