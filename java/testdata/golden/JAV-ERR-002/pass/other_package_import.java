// java-kind: library

package com.example;

import com.example.problems.Exception;

public class OtherPackageImport {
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
