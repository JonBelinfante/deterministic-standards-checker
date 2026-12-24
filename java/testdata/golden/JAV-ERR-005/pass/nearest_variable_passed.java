// java-kind: library

package com.example;

public class NearestVariablePassed {
    public void run() {
        try {
            work();
        } catch (IllegalStateException outer) {
            try {
                work();
            } catch (IllegalArgumentException inner) {
                throw new RuntimeException("failed", inner);
            }
        }
    }

    private void work() {
    }
}
