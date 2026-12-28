// java-kind: library

package com.example;

public class FieldGetBytes {
    private final String text = "abc";

    public byte[] run() {
        return text.getBytes();
    }
}
