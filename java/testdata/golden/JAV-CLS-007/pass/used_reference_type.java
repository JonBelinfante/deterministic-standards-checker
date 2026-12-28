// java-kind: library

package com.example;

public class UsedReferenceType {
    private static void work() {}

    Runnable task() {
        return UsedReferenceType::work;
    }
}
