// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.NoSuchProviderException;

public class WithProvider {
    public MessageDigest digest() throws NoSuchAlgorithmException, NoSuchProviderException {
        return MessageDigest.getInstance("MD5", "SUN");
    }
}
