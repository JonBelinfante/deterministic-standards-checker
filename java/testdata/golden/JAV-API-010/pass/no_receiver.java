// java-kind: library

package com.example;

public class NoReceiver {
    public byte[] run() {
        return getBytes();
    }

    public byte[] getBytes() {
        return new byte[0];
    }
}
