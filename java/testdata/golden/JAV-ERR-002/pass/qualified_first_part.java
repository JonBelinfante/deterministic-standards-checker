// java-kind: library

package com.example;

public class QualifiedFirstPart {
    public void run() {
        try {
            work();
        } catch (String.Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
