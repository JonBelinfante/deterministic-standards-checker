// java-kind: library

package com.example;

import java.security.NoSuchAlgorithmException;

public class QualifiedOtherPackage {
    public Object digest() throws NoSuchAlgorithmException {
        return com.example.crypto.MessageDigest.getInstance("MD5");
    }
}
