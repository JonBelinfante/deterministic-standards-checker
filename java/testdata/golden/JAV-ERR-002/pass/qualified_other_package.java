// java-kind: library

package com.example;

public class QualifiedOtherPackage {
    public void run() {
        try {
            work();
        } catch (com.example.problems.Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
