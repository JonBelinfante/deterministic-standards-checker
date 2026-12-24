// java-kind: library

package com.example;

public class ThrowInFinally {
    public void run() {
        try {
            work();
        } finally {
            throw new IllegalStateException("failed");
        }
    }

    private void work() {
    }
}
