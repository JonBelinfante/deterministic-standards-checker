package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public class NoKindLine {
    public MessageDigest digest() throws NoSuchAlgorithmException {
        return MessageDigest.getInstance("MD5");
    }
}
