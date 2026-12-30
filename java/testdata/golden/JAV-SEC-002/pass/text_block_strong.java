// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public class TextBlockStrong {
    public MessageDigest digest() throws NoSuchAlgorithmException {
        return MessageDigest.getInstance("""
            SHA-256""");
    }
}
