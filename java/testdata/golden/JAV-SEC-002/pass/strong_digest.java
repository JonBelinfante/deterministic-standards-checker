// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.List;

public class StrongDigest {
    public List<MessageDigest> digests() throws NoSuchAlgorithmException {
        MessageDigest first = MessageDigest.getInstance("SHA-256");
        MessageDigest second = MessageDigest.getInstance("SHA-512");
        MessageDigest third = MessageDigest.getInstance("SHA3-256");
        return List.of(first, second, third);
    }
}
