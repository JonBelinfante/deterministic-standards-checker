// java-kind: library

package com.example;

import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;

public class TwoFindings {
    public SecretKeySpec key() {
        IvParameterSpec iv = new IvParameterSpec("fedcba9876543210".getBytes());
        return new SecretKeySpec("0123456789abcdef".getBytes(), "AES");
    }
}
