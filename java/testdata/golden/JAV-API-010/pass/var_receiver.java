// java-kind: library

package com.example;

public class VarReceiver {
    public byte[] run() {
        var text = "abc";
        return text.getBytes();
    }
}
