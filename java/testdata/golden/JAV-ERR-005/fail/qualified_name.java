// java-kind: library

package com.example;

public class QualifiedName {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new java.lang.RuntimeException("failed");
        }
    }

    private void work() {
    }
}
