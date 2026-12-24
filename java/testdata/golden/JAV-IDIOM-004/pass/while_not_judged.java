// java-kind: library

package com.example;

public class WhileNotJudged {
    int measure(Object value) {
        int total = 0;
        while (value instanceof String) {
            total += ((String) value).length();
            value = null;
        }
        return total;
    }
}
