// java-kind: library

package com.example;

public class ThisCallReceiver {
    private final String name = "abc";

    public Object run() {
        return this.name().getBytes();
    }

    private String name() {
        return name;
    }
}
