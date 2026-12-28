// java-kind: library

package com.example;

import java.util.List;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.PBEKeySpec;
import javax.crypto.spec.SecretKeySpec;

public class LaterArguments {
    public List<Object> build(byte[] keyBytes, char[] password, byte[] iv) {
        SecretKeySpec key = new SecretKeySpec(keyBytes, 0, 16, "AES");
        PBEKeySpec spec = new PBEKeySpec(password, "salt".getBytes(), 1000, 256);
        IvParameterSpec vector = new IvParameterSpec(iv, 0, 16);
        return List.of(key, spec, vector);
    }
}
