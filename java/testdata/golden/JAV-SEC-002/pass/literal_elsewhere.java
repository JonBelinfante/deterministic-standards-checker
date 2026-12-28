// java-kind: library

package com.example;

import java.security.MessageDigest;

public class LiteralElsewhere {
    public boolean same(MessageDigest digest, byte[] first, byte[] second) {
        String name = "MD5";
        digest.update(name.getBytes());
        return MessageDigest.isEqual(first, second);
    }
}
