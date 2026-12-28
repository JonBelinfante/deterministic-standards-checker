// java-kind: library

package com.example;

import javax.crypto.spec.IvParameterSpec;

public class IvParameterSpecGetBytes {
    public IvParameterSpec vector() {
        return new IvParameterSpec("0123456789abcdef".getBytes());
    }
}
