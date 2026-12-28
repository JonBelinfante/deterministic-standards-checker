// java-kind: application

package com.example;

import javax.crypto.spec.SecretKeySpec;

public class ApplicationKind {
    public static void main(String[] args) {
        SecretKeySpec key = new SecretKeySpec("0123456789abcdef".getBytes(), "AES");
        System.out.println(key);
    }
}
