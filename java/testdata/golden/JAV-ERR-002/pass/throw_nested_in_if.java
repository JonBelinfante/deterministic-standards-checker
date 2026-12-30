// java-kind: library

package com.example;

public class ThrowNestedInIf {
    public void run(boolean retry) {
        try {
            work();
        } catch (Exception e) {
            if (retry) {
                throw new IllegalStateException("failed");
            }
        }
    }

    private void work() {
    }
}
