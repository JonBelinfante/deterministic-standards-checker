// java-kind: library

package com.example;

/** Holder. */
public class NestedValue {
    /** Runs. */
    @Outer(value = @Inner(value = 1))
    public void run() {
    }
}
