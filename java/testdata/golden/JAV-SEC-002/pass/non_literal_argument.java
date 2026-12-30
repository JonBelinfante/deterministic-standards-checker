// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.List;

public class NonLiteralArgument {
    private static final String ALGORITHM = "MD5";

    public List<MessageDigest> digests(String name) throws NoSuchAlgorithmException {
        MessageDigest first = MessageDigest.getInstance(name);
        MessageDigest second = MessageDigest.getInstance(ALGORITHM);
        return List.of(first, second);
    }
}
