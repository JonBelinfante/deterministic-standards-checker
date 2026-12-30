// java-kind: library

package com.example;

public record NoncanonicalExtraParameter(
        int first,
        int second,
        int third,
        int fourth,
        int fifth) {
    public NoncanonicalExtraParameter(
            int first,
            int second,
            int third,
            int fourth,
            int fifth,
            int sixth) {
        this(first, second, third, fourth, fifth);
    }
}
