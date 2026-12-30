// java-kind: library

package com.example;

public class SwitchInsideFinally {
    public void run(int code) {
        try {
            work();
        } finally {
            switch (code) {
                case 1:
                    cleanup();
                    break;
                default:
                    break;
            }
        }
    }

    private void work() {
    }

    private void cleanup() {
    }
}
