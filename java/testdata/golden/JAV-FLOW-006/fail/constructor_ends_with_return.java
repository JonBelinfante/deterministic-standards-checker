// java-kind: library

package com.example;

public class ConstructorEndsWithReturn {
    private final int size;

    ConstructorEndsWithReturn(int size) {
        this.size = size;
        return;
    }
}
