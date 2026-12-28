// java-kind: library

package com.example;

public class OverloadUsedOnlyByOverload {
    private int total(int value) {
        return value;
    }

    private int total(String text) {
        return total(text.length());
    }

    int run() {
        return 0;
    }
}
