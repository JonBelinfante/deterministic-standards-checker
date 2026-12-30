// java-kind: library

package com.example;

public class ClassThisCallOnly {
    private final int total;

    public ClassThisCallOnly(int total) {
        this.total = total;
    }

    public ClassThisCallOnly(
            int first,
            int second,
            int third,
            int fourth,
            int fifth,
            int sixth) {
        this(first + second + third + fourth + fifth + sixth);
    }
}
