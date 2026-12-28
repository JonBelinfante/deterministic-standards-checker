// java-kind: library

package com.example;

import java.security.MessageDigest;

public class NoArguments {
    public MessageDigest digest() {
        return MessageDigest.getInstance();
    }
}
