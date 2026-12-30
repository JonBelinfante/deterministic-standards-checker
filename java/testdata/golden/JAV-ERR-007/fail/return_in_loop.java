// java-kind: library

package com.example;

public class ReturnInLoop {
    public int run() {
        try {
            work();
        } finally {
            for (int i = 0; i < 3; i++) {
                return 1;
            }
        }
        return 0;
    }

    private void work() {
    }
}
