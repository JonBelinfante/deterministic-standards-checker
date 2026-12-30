// java-kind: library

package com.example;

public record RecordThisCallOnly(
        int first,
        int second,
        int third,
        int fourth,
        int fifth) {
    public RecordThisCallOnly(
            int first,
            int second,
            int third,
            int fourth,
            int fifth,
            int sixth) {
        this(first, second, third, fourth, fifth + sixth);
    }
}
