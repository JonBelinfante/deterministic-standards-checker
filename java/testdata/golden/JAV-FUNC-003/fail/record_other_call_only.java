// java-kind: library

package com.example;

public record RecordOtherCallOnly(int total) {
    public RecordOtherCallOnly(int first, int second, int third, int fourth, int fifth, int sixth) {
        init();
    }

    private static void init() {
    }
}
