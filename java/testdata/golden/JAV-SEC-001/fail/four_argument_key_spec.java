// java-kind: library

package com.example;

import javax.crypto.spec.SecretKeySpec;

public class FourArgumentKeySpec {
    public SecretKeySpec key() {
        return new SecretKeySpec("0123456789abcdef".getBytes(), 0, 16, "AES");
    }
}
