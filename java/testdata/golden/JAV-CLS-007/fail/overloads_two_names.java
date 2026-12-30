// java-kind: library

package com.example;

public class OverloadsTwoNames {
    private int scale(int value) {
        return value;
    }

    private int shift(int value) {
        return value;
    }

    private int scale(String value) {
        return 0;
    }

    private int shift(String value) {
        return 0;
    }

    int run() {
        return 0;
    }
}
