// java-kind: library

package com.example;

public class NotImported {
    public Object key() {
        return new SecretKeySpec("0123456789abcdef".getBytes(), "AES");
    }
}
