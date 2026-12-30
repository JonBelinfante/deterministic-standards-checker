// java-kind: library

package com.example;

public record CompactConstructorNoList(
        int first,
        int second,
        int third,
        int fourth,
        int fifth,
        int sixth) {
    public CompactConstructorNoList {
        if (first < 0) {
            throw new IllegalArgumentException();
        }
    }
}
