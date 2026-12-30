// java-kind: library

package com.example;

public class ThrowInTryOnly {
    public void run() {
        try {
            throw new IllegalStateException("failed");
        } catch (Exception e) {
            System.err.println("failed");
        }
    }
}
