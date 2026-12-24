// java-kind: library

package com.example;

public class TernaryNotJudged {
    int measure(Object value) {
        return value instanceof String ? ((String) value).length() : 0;
    }
}
