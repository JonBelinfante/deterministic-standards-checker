// java-kind: library

package com.example;

public class OverloadsUnused {
    private int scale(int value) {
        return value;
    }

    private int scale(String value) {
        return 0;
    }

    private int scale(long value) {
        return 0;
    }

    int run() {
        return 0;
    }
}
