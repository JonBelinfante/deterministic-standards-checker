// java-kind: library

package com.example;

import java.security.NoSuchAlgorithmException;
import java.security.Signature;
import java.util.List;
import javax.crypto.Mac;

public class OtherGetInstance {
    public List<Object> build() throws NoSuchAlgorithmException {
        Mac mac = Mac.getInstance("HmacMD5");
        Signature signature = Signature.getInstance("SHA1withRSA");
        return List.of(mac, signature);
    }
}
