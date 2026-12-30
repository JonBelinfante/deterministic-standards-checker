// java-kind: library

package com.example;

public class ThisTarget {
    private String text = "";

    void repeat(String part, int times) {
        for (int round = 0; round < times; round++) {
            this.text += part;
        }
    }
}
