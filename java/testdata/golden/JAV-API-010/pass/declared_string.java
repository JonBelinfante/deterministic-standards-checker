// java-kind: library

package com.example;

public class DeclaredString {
    public Object run(byte[] bytes) {
        return new String(bytes);
    }

    private static final class String {
        String(byte[] bytes) {
        }
    }
}
