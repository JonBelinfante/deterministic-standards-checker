// java-kind: library

package com.example;

public class ConcatenationAssignment {
    String repeat(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text = text + part;
        }
        return text;
    }
}
