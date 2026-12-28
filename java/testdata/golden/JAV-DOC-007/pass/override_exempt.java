// java-kind: library

package com.example;

/** Holder. */
public class OverrideExempt implements AutoCloseable {
    /** Closes the holder. */
    @Override
    public void close() throws Exception {
    }
}
