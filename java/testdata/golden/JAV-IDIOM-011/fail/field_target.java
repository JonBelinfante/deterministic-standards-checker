// java-kind: library

package com.example;

public class FieldTarget {
    private String text = "";

    void repeat(String part, int times) {
        for (int round = 0; round < times; round++) {
            text += part;
        }
    }
}
