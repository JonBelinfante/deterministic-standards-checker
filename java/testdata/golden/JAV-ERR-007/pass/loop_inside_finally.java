// java-kind: library

package com.example;

public class LoopInsideFinally {
    public void run() {
        try {
            work();
        } finally {
            for (int i = 0; i < 3; i++) {
                if (i == 1) {
                    continue;
                }
                if (i == 2) {
                    break;
                }
            }
        }
    }

    private void work() {
    }
}
