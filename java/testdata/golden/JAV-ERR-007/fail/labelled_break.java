// java-kind: library

package com.example;

public class LabelledBreak {
    public void run() {
        outer:
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                try {
                    work();
                } finally {
                    break outer;
                }
            }
        }
    }

    private void work() {
    }
}
