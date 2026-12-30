// java-kind: library

package com.example;

import javax.crypto.spec.PBEKeySpec;

public class PbeKeySpecToCharArray {
    public PBEKeySpec spec() {
        return new PBEKeySpec("password".toCharArray());
    }
}
