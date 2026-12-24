// java-kind: application

package com.example;

public class ApplicationKind {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed");
        }
    }

    private void work() {
    }
}
