// java-kind: test

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public class TestKindNotJudgedTest {
    public MessageDigest digest() throws NoSuchAlgorithmException {
        return MessageDigest.getInstance("MD5");
    }
}
