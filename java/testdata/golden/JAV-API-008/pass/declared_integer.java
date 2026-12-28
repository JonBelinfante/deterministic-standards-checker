// java-kind: library

package com.example;

public class DeclaredInteger {
    public Object run() {
        return new Integer(5);
    }

    private static final class Integer {
        Integer(int value) {
        }
    }
}
