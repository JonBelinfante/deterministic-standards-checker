// java-kind: library

package com.example;

public class OverrideWithOtherAnnotation implements AutoCloseable {
    @Deprecated
    @Override
    public void close() throws Exception {
    }
}
