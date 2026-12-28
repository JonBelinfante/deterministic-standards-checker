// java-kind: library

package com.example;

public class ArrayElementTarget {
    String[] repeat(String part, int times) {
        String[] parts = new String[1];
        parts[0] = "";
        for (int round = 0; round < times; round++) {
            parts[0] += part;
        }
        return parts;
    }
}
