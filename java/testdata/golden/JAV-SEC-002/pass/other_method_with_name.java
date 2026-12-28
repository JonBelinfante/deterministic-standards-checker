// java-kind: library

package com.example;

import java.security.MessageDigest;

public class OtherMethodWithName {
    public boolean same(byte[] other) {
        return MessageDigest.isEqual("MD5", other);
    }
}
