// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public class Sha1NoHyphen {
    public MessageDigest digest() throws NoSuchAlgorithmException {
        return MessageDigest.getInstance("SHA1");
    }
}
