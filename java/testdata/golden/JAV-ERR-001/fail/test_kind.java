// java-kind: test

package com.example;

public class TestKindTest {
    public void run(String text) {
        try {
            Integer.parseInt(text);
        } catch (NumberFormatException e) {
        }
    }
}
