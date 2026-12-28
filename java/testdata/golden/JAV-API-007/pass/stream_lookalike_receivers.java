// java-kind: library

package com.example;

public class StreamLookalikeReceivers {
    public void run(String text) {
        Object named = java.lang.System;
        System.in.println(text);
        System.foo.println(text);
        System.out().println(text);
    }
}
