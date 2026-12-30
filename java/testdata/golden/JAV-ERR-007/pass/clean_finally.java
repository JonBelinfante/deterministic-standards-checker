// java-kind: library

package com.example;

public class CleanFinally {
    public void run() {
        try {
            work();
        } finally {
            cleanup();
        }
    }

    private void work() {
    }

    private void cleanup() {
    }
}
