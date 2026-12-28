// java-kind: library

package com.example;

public class RepeatedDeclarations {
    private final String text = "abc";

    public byte[] first() {
        return text.getBytes();
    }

    public byte[] second(String text) {
        return text.getBytes();
    }
}
