// java-kind: test

package com.example;

public class TestKindNotJudgedTest {
    String repeat(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }
}
