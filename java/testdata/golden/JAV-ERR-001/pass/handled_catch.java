// java-kind: library

package com.example;

public class HandledCatch {
    public int run(String text) {
        try {
            return Integer.parseInt(text);
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("bad number", e);
        }
    }
}
