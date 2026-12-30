// java-kind: library

package com.example;

public class JavaLangString {
    String repeat(String part, int times) {
        java.lang.String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }
}
