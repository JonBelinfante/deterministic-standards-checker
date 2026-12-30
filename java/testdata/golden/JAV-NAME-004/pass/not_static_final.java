// java-kind: library

package com.example;

public class NotStaticFinal {
    private final int maxSize = 1;
    private static int counter;

    void run() {
        final int localMax = 1;
    }
}
