// java-kind: library

package com.example;

public class TryResourceExistingBadName {
    void run(AutoCloseable Existing) {
        try (Existing) {
        }
    }
}
