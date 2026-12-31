// java-kind: library

package com.example;

public class CloseUnqualified {
    public void run() {
        try {
            close();
        } catch (Exception e) {
            System.err.println("not closed");
        }
    }

    private void close() {
    }
}
