// java-kind: library

package com.example;

import java.util.List;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.PBEKeySpec;
import javax.crypto.spec.SecretKeySpec;

public class KeyFromOutside {
    public List<Object> build(byte[] keyBytes, char[] password, byte[] salt, byte[] iv) {
        SecretKeySpec key = new SecretKeySpec(keyBytes, "AES");
        PBEKeySpec spec = new PBEKeySpec(password, salt, 1000, 256);
        IvParameterSpec vector = new IvParameterSpec(iv);
        return List.of(key, spec, vector);
    }
}
