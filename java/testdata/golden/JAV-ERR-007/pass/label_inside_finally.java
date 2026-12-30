// java-kind: library

package com.example;

public class LabelInsideFinally {
    public void run() {
        try {
            work();
        } finally {
            inner:
            for (int i = 0; i < 3; i++) {
                for (int j = 0; j < 3; j++) {
                    break inner;
                }
            }
        }
    }

    private void work() {
    }
}
