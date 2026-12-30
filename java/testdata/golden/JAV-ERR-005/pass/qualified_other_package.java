// java-kind: library

package com.example;

public class QualifiedOtherPackage {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new com.example.problems.RuntimeException("failed");
        }
    }

    private void work() {
    }
}
