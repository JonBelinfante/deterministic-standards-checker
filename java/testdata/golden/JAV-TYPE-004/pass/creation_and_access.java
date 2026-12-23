// java-kind: library

package com.example;

public class CreationAndAccess {
    int first(int[] values) {
        int[] copy = new int[values.length];
        return values[0] + copy[0];
    }
}
