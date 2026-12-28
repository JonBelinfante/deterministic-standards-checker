// java-kind: library

package com.example;

public class InsideExpression {
    String repeat(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            emit(text += part);
        }
        return text;
    }

    void emit(String value) {
    }
}
