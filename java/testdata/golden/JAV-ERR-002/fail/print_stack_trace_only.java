// java-kind: library

package com.example;

public class PrintStackTraceOnly {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private void work() {
    }
}
