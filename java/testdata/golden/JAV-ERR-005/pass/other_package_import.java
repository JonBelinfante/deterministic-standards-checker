// java-kind: library

package com.example;

import com.example.problems.RuntimeException;

public class OtherPackageImport {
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
