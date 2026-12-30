// java-kind: library

package com.example;

public class AnonymousSubclassBody {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed") { };
        }
    }

    private void work() {
    }
}
