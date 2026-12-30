// java-kind: library

package com.example;

public class InIf {
    public void run(boolean strict) {
        try {
            work();
        } catch (IllegalStateException e) {
            if (strict) {
                throw new RuntimeException("failed");
            }
        }
    }

    private void work() {
    }
}
