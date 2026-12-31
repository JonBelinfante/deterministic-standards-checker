// java-kind: library

package com.example;

public record RecordThisCallOtherTypes(
        int first,
        int second,
        int third,
        int fourth,
        int fifth,
        int sixth) {
    public RecordThisCallOtherTypes(
            long first,
            long second,
            long third,
            long fourth,
            long fifth,
            long sixth) {
        // The components are narrower than the parameters.
        this((int) first, (int) second, (int) third, (int) fourth, (int) fifth, (int) sixth);
    }
}
