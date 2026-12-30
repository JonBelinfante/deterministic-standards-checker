// java-kind: library

package com.example;

public class TwoJumps {
    public int run(boolean flag) {
        try {
            work();
        } finally {
            if (flag) {
                return 1;
            }
            throw new IllegalStateException("failed");
        }
    }

    private void work() {
    }
}
