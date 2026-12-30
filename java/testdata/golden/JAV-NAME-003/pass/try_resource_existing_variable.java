// java-kind: library

package com.example;

public class TryResourceExistingVariable {
    void run(AutoCloseable existing) {
        try (existing) {
        }
    }
}
