// java-kind: library

package com.example;

public class UnnamedCatchParameter {
    void run() {
        try {
            compute();
        } catch (Exception _) {
            compute();
        }
    }
}
