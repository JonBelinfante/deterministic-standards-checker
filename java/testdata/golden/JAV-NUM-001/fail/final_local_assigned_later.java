// java-kind: library

package com.example;

public class FinalLocalAssignedLater {
    int scale(int value) {
        final int factor;
        factor = 30;
        return value * factor;
    }
}
