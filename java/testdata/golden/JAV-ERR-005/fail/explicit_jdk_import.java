// java-kind: library

package com.example;

import java.lang.RuntimeException;

public class ExplicitJdkImport {
    public void run() {
        try {
            work();
        } catch (IllegalStateException e) {
            throw new RuntimeException("failed");
        }
    }

    private void work() {
    }
}
