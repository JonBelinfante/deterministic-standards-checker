// java-kind: library

package com.example;

public class CatchesThrowable {
    public void run() {
        try {
            work();
        } catch (Throwable t) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
