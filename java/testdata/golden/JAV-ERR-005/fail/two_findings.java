// java-kind: library

package com.example;

public class TwoFindings {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("one");
        }
        try {
            work();
        } catch (IllegalArgumentException e) {
            throw new RuntimeException("two");
        }
    }

    private void work() {
    }
}
