// java-kind: library

package com.example;

import javax.crypto.spec.IvParameterSpec;

public class ArrayInitialiserIv {
    public IvParameterSpec vector() {
        return new IvParameterSpec(new byte[] {1, 2, 3, 4});
    }
}
