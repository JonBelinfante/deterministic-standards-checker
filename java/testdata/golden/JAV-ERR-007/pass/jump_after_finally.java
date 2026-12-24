// java-kind: library

package com.example;

public class JumpAfterFinally {
    public int run() {
        try {
            work();
        } finally {
            cleanup();
        }
        return 1;
    }

    private void work() {
    }

    private void cleanup() {
    }
}
