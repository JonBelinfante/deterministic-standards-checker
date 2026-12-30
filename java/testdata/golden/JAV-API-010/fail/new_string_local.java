// java-kind: library

package com.example;

public class NewStringLocal {
    private final byte[] stored = {1, 2};

    public String run() {
        byte[] bytes = stored;
        return new String(bytes);
    }
}
