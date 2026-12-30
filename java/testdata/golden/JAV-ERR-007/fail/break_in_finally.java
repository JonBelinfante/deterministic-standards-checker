// java-kind: library

package com.example;

public class BreakInFinally {
    public void run() {
        while (true) {
            try {
                work();
            } finally {
                break;
            }
        }
    }

    private void work() {
    }
}
