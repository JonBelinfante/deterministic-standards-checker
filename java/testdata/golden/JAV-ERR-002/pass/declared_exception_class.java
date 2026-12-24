// java-kind: library

package com.example;

public class DeclaredExceptionClass {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }

    private static class Exception extends RuntimeException {
    }
}
