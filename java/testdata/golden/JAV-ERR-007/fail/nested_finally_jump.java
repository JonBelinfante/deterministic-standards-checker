// java-kind: library

package com.example;

public class NestedFinallyJump {
    public int run() {
        try {
            work();
        } finally {
            try {
                cleanup();
            } finally {
                return 1;
            }
        }
    }

    private void work() {
    }

    private void cleanup() {
    }
}
