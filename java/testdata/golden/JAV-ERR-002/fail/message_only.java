// java-kind: library

package com.example;

public class MessageOnly {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            System.err.println(e.getMessage());
        }
    }

    private void work() {
    }
}
