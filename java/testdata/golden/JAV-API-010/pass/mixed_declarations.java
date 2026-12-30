// java-kind: library

package com.example;

public class MixedDeclarations {
    private final String data = "abc";

    public byte[] first() {
        return data.getBytes();
    }

    public byte[] second(Chunk data) {
        return data.getBytes();
    }

    private interface Chunk {
        byte[] getBytes();
    }
}
