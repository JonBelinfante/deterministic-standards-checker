// java-kind: library

package com.example;

public class InnerThrowExemptsOuter {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            try {
                work();
            } catch (Exception inner) {
                throw new IllegalStateException("failed", inner);
            }
        }
    }

    private void work() {
    }
}
