package com.example;

import javax.crypto.spec.SecretKeySpec;

public class NoKindLine {
    public SecretKeySpec key() {
        return new SecretKeySpec("0123456789abcdef".getBytes(), "AES");
    }
}
