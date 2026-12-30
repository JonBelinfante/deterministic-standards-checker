// java-kind: library

package com.example;

public class FinalLocal {
    int scale(int value) {
        final int factor = 30;
        return value * factor;
    }
}
