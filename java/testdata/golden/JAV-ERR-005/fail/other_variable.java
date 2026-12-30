// java-kind: library

package com.example;

public class OtherVariable {
    public void run(Throwable other) {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed", other);
        }
    }

    private void work() {
    }
}
