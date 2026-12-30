// java-kind: library

package com.example;

public class DeclaredInFile {
    public Object key() {
        return new SecretKeySpec("0123456789abcdef".getBytes(), "AES");
    }

    private static final class SecretKeySpec {
        SecretKeySpec(byte[] key, String algorithm) {
        }
    }
}
