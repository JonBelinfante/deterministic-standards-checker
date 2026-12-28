// java-kind: library

package com.example;

public class CallReceiver {
    public byte[] first(String text) {
        return text.trim().getBytes();
    }

    public byte[] second() {
        return getName().getBytes();
    }

    private String getName() {
        return "abc";
    }
}
