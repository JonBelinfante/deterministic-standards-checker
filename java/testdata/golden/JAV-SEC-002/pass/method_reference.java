// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public class MethodReference {
    private interface Loader {
        MessageDigest load(String name) throws NoSuchAlgorithmException;
    }

    public MessageDigest digest(String name) throws NoSuchAlgorithmException {
        Loader first = java.security.MessageDigest::getInstance;
        Loader second = MessageDigest::getInstance;
        return name.isEmpty() ? first.load(name) : second.load(name);
    }
}
