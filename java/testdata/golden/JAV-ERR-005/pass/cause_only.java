// java-kind: library

package com.example;

public class CauseOnly {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException(e);
        }
    }

    private void work() {
    }
}
