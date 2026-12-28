// java-kind: library

package com.example;

public class ParameterTarget {
    String repeat(String text, String part, int times) {
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }
}
