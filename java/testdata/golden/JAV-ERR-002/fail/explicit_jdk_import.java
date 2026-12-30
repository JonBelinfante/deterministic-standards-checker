// java-kind: library

package com.example;

import java.lang.Exception;

public class ExplicitJdkImport {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private void work() {
    }
}
