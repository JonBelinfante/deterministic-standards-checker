// java-kind: library

package com.example;

public class BitAssignments {
    int mix(int value) {
        int result = value;
        result &= 255;
        result |= 256;
        result ^= 384;
        result <<= 8;
        result >>= 3;
        result >>>= 4;
        return result;
    }
}
