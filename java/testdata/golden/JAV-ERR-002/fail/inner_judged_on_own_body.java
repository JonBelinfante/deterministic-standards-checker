// java-kind: library

package com.example;

public class InnerJudgedOnOwnBody {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            try {
                work();
            } catch (Exception inner) {
                System.err.println("failed");
            }
            throw new IllegalStateException("failed", e);
        }
    }

    private void work() {
    }
}
