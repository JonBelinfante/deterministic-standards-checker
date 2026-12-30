// java-kind: library

package com.example;

import javax.crypto.spec.PBEKeySpec;

public class PbeKeySpecFourArguments {
    public PBEKeySpec spec(byte[] salt) {
        return new PBEKeySpec("password".toCharArray(), salt, 1000, 256);
    }
}
