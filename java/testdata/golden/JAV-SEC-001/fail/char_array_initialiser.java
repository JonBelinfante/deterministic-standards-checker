// java-kind: library

package com.example;

import javax.crypto.spec.PBEKeySpec;

public class CharArrayInitialiser {
    public PBEKeySpec spec() {
        return new PBEKeySpec(new char[] {'p', 'w'});
    }
}
