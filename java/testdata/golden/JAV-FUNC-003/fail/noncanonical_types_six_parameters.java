// java-kind: library

package com.example;

public record NoncanonicalTypesSixParameters(
        int first,
        int second,
        int third,
        int fourth,
        int fifth,
        int sixth) {
    public NoncanonicalTypesSixParameters(
            long first,
            long second,
            long third,
            long fourth,
            long fifth,
            long sixth) {
        this((int) first, (int) second, (int) third, (int) fourth, (int) fifth, (int) sixth);
    }
}
