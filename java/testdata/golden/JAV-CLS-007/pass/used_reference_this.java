// java-kind: library

package com.example;

public class UsedReferenceThis {
    private void work() {}

    Runnable task() {
        return this::work;
    }
}
