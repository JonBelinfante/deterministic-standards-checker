// java-kind: library

package com.example;

public class NotNumericLiterals {
    String label() {
        // retry 30 times
        char digit = '7';
        String text = "42";
        return text + digit;
    }
}
