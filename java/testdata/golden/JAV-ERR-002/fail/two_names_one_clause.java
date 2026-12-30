// java-kind: library

package com.example;

public class TwoNamesOneClause {
    public void run() {
        try {
            work();
        } catch (Exception | Throwable e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
