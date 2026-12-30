// java-kind: library

package com.example;

public class MultiCatch {
    public void run() {
        try {
            work();
        } catch (Error | Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
