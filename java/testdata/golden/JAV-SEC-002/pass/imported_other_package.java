// java-kind: library

package com.example;

import com.example.crypto.MessageDigest;

public class ImportedOtherPackage {
    public MessageDigest digest() throws Exception {
        return MessageDigest.getInstance("MD5");
    }
}
