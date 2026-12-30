// java-kind: library

package com.example;

import java.util.List;
import javax.crypto.spec.PBEKeySpec;
import javax.crypto.spec.SecretKeySpec;

public class CallReceiver {
    public List<Object> build() {
        SecretKeySpec key = new SecretKeySpec(System.getenv("APP_KEY").getBytes(), "AES");
        PBEKeySpec spec = new PBEKeySpec(System.getenv("APP_PASSWORD").toCharArray());
        return List.of(key, spec);
    }
}
