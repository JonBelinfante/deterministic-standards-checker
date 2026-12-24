// java-kind: library

package com.example;

public class QualifiedException {
    public void run() {
        try {
            work();
        } catch (java.lang.Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
