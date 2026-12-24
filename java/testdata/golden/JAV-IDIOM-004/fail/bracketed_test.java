// java-kind: library

package com.example;

public class BracketedTest {
    int measure(Object value) {
        if ((value instanceof String)) {
            String text = (String) value;
            return text.length();
        }
        return 0;
    }
}
