// java-kind: library

package com.example;

public class OverloadsOneUsed {
    private int scale(int value) {
        return value;
    }

    private int scale(String value) {
        return 0;
    }

    int run() {
        return scale(1);
    }
}
