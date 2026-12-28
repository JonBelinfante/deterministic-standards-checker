// java-kind: library

package com.example;

public class NewStringMixedDeclarations {
    public String first(byte[] data) {
        return new String(data);
    }

    public String second(char[] data) {
        return new String(data);
    }
}
