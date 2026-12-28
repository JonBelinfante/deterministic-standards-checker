// java-kind: library

package com.example;

import javax.crypto.spec.SecretKeySpec;

public class TextBlockGetBytes {
    public SecretKeySpec key() {
        return new SecretKeySpec("""
            0123456789abcdef""".getBytes(), "AES");
    }
}
