// java-kind: library

package com.example;

public class QualifiedFirstPart {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new String.RuntimeException("failed");
        }
    }

    private void work() {
    }
}
