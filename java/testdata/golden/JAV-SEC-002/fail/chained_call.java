// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public class ChainedCall {
    public byte[] digest(byte[] data) throws NoSuchAlgorithmException {
        return MessageDigest.getInstance("MD5").digest(data);
    }
}
