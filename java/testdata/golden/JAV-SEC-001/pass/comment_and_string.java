// java-kind: library

package com.example;

public class CommentAndString {
    // Not new SecretKeySpec("0123456789abcdef".getBytes(), "AES").
    /* Nor new PBEKeySpec("password".toCharArray()). */
    public String text() {
        return "new IvParameterSpec(\"0123456789abcdef\".getBytes())";
    }
}
