// java-kind: library

package com.example;

public class FullyQualifiedKeySpec {
    public Object key() {
        return new javax.crypto.spec.SecretKeySpec("0123456789abcdef".getBytes(), "AES");
    }
}
