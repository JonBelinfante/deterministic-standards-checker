// java-kind: library

package com.example;

public class NoArguments {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException();
        }
    }

    private void work() {
    }
}
