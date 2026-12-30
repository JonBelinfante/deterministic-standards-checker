// java-kind: library

package com.example;

public class NotParsed {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed");
        }
        return
    }

    private void work() {
    }
}
