// java-kind: library

package com.example;

public class BitOperatorsNotCounted {
    int mix(int a, int b) {
        int low = a & b;
        int high = a | b;
        int both = (a & b) | (a ^ b);
        boolean flags = (a & 1) != 0 | (b & 1) != 0;
        boolean again = (a & 2) != 0 & (b & 2) != 0;
        return both;
    }
}
