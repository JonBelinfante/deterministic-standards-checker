// java-kind: library

package com.example;

import com.example.crypto.SecretKeySpec;

public class ImportedOtherPackage {
    public SecretKeySpec key() {
        return new SecretKeySpec("0123456789abcdef".getBytes(), "AES");
    }
}
