// java-kind: library

package com.example;

public class ThisNameGetBytes {
    private final String text = "abc";

    public byte[] run() {
        return this.text.getBytes();
    }
}
