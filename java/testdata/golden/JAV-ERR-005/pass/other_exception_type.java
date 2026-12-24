// java-kind: library

package com.example;

public class OtherExceptionType {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new IllegalArgumentException("failed");
        }
    }

    private void work() {
    }
}
