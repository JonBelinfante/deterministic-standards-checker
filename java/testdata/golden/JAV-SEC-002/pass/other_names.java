// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.List;

public class OtherNames {
    public List<MessageDigest> digests() throws NoSuchAlgorithmException {
        MessageDigest first = MessageDigest.getInstance("SHA-224");
        MessageDigest second = MessageDigest.getInstance("SHA-384");
        MessageDigest third = MessageDigest.getInstance("sha3-512");
        return List.of(first, second, third);
    }
}
