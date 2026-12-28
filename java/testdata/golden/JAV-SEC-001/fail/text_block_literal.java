// java-kind: library

package com.example;

import javax.crypto.spec.IvParameterSpec;

public class TextBlockLiteral {
    public IvParameterSpec vector() {
        return new IvParameterSpec("""
            0123456789abcdef""");
    }
}
