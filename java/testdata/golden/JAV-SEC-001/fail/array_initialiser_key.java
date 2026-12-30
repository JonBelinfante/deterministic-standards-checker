// java-kind: library

package com.example;

import javax.crypto.spec.SecretKeySpec;

public class ArrayInitialiserKey {
    public SecretKeySpec key() {
        return new SecretKeySpec(new byte[] {1, 2, 3, 4}, "AES");
    }
}
