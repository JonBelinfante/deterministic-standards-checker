// java-kind: library

package com.example;

public class UndeclaredTarget {
    void repeat(String part, int times) {
        for (int round = 0; round < times; round++) {
            text += part;
        }
    }
}
