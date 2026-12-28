// java-kind: library

package com.example;

/** Holder. */
public class InnerArray {
    /** Runs. */
    @Outer(@Inner({"a"}))
    public void run() {
    }
}
