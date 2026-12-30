// java-kind: library

package com.example;

public class TwoFindings {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            System.err.println("one");
        }
        try {
            work();
        } catch (Throwable t) {
            System.err.println("two");
        }
    }

    private void work() {
    }
}
