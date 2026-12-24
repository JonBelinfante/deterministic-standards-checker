// java-kind: library

package com.example;

public class PassedToCall {
    public void run() {
        try {
            work();
        } catch (Exception ex) {
            report("failed", ex);
        }
    }

    private void report(String message, Throwable cause) {
    }

    private void work() {
    }
}
