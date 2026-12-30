// java-kind: library

package com.example;

public class OtherTypeReceiver {
    public byte[] run(ByteChunk chunk) {
        return chunk.getBytes();
    }

    private interface ByteChunk {
        byte[] getBytes();
    }
}
