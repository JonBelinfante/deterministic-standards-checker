// java-kind: library

package com.example;

public class OverrideExempt implements AutoCloseable {
    @Override
    public void close() throws Exception {
    }
}
