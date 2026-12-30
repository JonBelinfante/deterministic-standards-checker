// java-kind: library

package com.example;

public class LabelledBlockInsideFinally {
    public void run(boolean flag) {
        try {
            work();
        } finally {
            done: {
                if (flag) {
                    break done;
                }
                cleanup();
            }
        }
    }

    private void work() {
    }

    private void cleanup() {
    }
}
