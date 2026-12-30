// java-kind: library

package com.example;

public class ContinueInSwitchInFinally {
    public void run() {
        for (int i = 0; i < 3; i++) {
            try {
                work();
            } finally {
                switch (i) {
                    case 1:
                        continue;
                    default:
                        break;
                }
            }
        }
    }

    private void work() {
    }
}
