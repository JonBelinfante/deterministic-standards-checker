// java-kind: library

package com.example;

/** Holder. */
public class InnerValueOnly {
    /** Runs. */
    @Outer(@Inner(value = 1))
    public void run() {
    }
}
