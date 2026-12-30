// java-kind: library

package com.example;

public class SpecificCatches {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            System.err.println("state");
        } catch (ExceptionInInitializerError | RuntimeException e) {
            System.err.println("other");
        }
    }

    private void work() {
    }
}
