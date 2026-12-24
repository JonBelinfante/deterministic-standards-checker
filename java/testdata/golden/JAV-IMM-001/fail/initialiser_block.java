// java-kind: library

package com.example;

public class InitialiserBlock {
    private int size;

    {
        size = 1;
    }

    public int size() {
        return size;
    }
}
