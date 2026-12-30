// java-kind: library

package com.example;

import java.util.List;
import javax.crypto.spec.PBEKeySpec;
import javax.crypto.spec.SecretKeySpec;

public class NameReceiver {
    private static final String KEY = "0123456789abcdef";

    public List<Object> build(String text, String password) {
        SecretKeySpec key = new SecretKeySpec(KEY.getBytes(), "AES");
        SecretKeySpec other = new SecretKeySpec(text.getBytes(), "AES");
        PBEKeySpec spec = new PBEKeySpec(password.toCharArray());
        return List.of(key, other, spec);
    }
}
