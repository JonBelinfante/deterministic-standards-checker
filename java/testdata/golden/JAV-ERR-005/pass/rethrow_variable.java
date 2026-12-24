// java-kind: library

package com.example;

public class RethrowVariable {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw e;
        }
    }

    private void work() {
    }
}
