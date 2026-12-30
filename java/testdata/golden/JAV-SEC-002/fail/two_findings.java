// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public class TwoFindings {
    public byte[] both(byte[] data) throws NoSuchAlgorithmException {
        MessageDigest first = MessageDigest.getInstance("MD5");
        MessageDigest second = MessageDigest.getInstance("SHA-1");
        return second.digest(first.digest(data));
    }
}
