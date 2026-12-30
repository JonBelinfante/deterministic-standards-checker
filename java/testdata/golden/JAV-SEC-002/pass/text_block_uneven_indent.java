// java-kind: library

package com.example;

import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public class TextBlockUnevenIndent {
    public MessageDigest delimiterLeft() throws NoSuchAlgorithmException {
        return MessageDigest.getInstance("""
            MD5\
        """);
    }

    public MessageDigest firstLineRight() throws NoSuchAlgorithmException {
        return MessageDigest.getInstance("""
                \
            MD5""");
    }

    public MessageDigest lastLineRight() throws NoSuchAlgorithmException {
        return MessageDigest.getInstance("""
            \
                MD5""");
    }
}
