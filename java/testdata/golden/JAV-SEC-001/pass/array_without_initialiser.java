// java-kind: library

package com.example;

import java.security.SecureRandom;
import java.util.List;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.PBEKeySpec;
import javax.crypto.spec.SecretKeySpec;

public class ArrayWithoutInitialiser {
    public List<Object> build(SecureRandom random) {
        SecretKeySpec key = new SecretKeySpec(new byte[16], "AES");
        PBEKeySpec spec = new PBEKeySpec(new char[8]);
        byte[] bytes = new byte[16];
        random.nextBytes(bytes);
        IvParameterSpec vector = new IvParameterSpec(bytes);
        return List.of(key, spec, vector);
    }
}
