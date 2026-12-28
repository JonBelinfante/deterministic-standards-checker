// java-kind: library

package com.example;

import java.security.NoSuchAlgorithmException;

public class QualifiedCall {
    public java.security.MessageDigest digest() throws NoSuchAlgorithmException {
        return java.security.MessageDigest.getInstance("MD5");
    }
}
