// java-kind: library

package com.example;

public class InCatch {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            e.printStackTrace();
        }
    }

    private void work() {
    }
}
