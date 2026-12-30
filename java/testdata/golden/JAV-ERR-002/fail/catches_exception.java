// java-kind: library

package com.example;

public class CatchesException {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
