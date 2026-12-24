// java-kind: library

package com.example;

public class LabelledBreakFromInnerLoop {
    public void run() {
        outer:
        for (int i = 0; i < 3; i++) {
            try {
                work();
            } finally {
                for (int j = 0; j < 3; j++) {
                    break outer;
                }
            }
        }
    }

    private void work() {
    }
}
