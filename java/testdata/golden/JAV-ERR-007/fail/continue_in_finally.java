// java-kind: library

package com.example;

public class ContinueInFinally {
    public void run() {
        for (int i = 0; i < 3; i++) {
            try {
                work();
            } finally {
                continue;
            }
        }
    }

    private void work() {
    }
}
