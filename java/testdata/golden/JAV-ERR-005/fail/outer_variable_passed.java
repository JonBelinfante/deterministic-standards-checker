// java-kind: library

package com.example;

public class OuterVariablePassed {
    public void run() {
        try {
            work();
        } catch (IllegalStateException outer) {
            try {
                work();
            } catch (IllegalArgumentException inner) {
                throw new RuntimeException("failed", outer);
            }
        }
    }

    private void work() {
    }
}
