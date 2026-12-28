// java-kind: library

package com.example;

public class NewStringOther {
    public Object[] run(char[] chars, byte[] bytes, StringBuilder builder) {
        return new Object[] {
            new String(chars),
            new String("abc"),
            new String(bytes, 0, 5),
            new String(unknown),
            new String(builder),
            new String(getBytes()),
        };
    }

    private byte[] getBytes() {
        return new byte[0];
    }
}
