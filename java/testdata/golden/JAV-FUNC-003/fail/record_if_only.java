// java-kind: library

package com.example;

public record RecordIfOnly(int total) {
    public RecordIfOnly(int first, int second, int third, int fourth, int fifth, int sixth) {
        if (first > sixth) {
            throw new IllegalArgumentException();
        }
    }
}
