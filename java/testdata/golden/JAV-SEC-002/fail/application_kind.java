// java-kind: application

package com.example;

import java.security.MessageDigest;

public class ApplicationKind {
    public static void main(String[] args) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("MD5");
        System.out.println(digest.getAlgorithm());
    }
}
