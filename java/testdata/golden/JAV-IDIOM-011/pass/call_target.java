// java-kind: library

package com.example;

public class CallTarget {
    private String text = "";

    CallTarget next() {
        return this;
    }

    void repeat(String part, int times) {
        for (int round = 0; round < times; round++) {
            next().text += part;
        }
    }
}
