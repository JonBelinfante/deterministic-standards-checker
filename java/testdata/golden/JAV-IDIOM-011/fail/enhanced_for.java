// java-kind: library

package com.example;

public class EnhancedFor {
    String join(String[] parts) {
        String text = "";
        for (String part : parts) {
            text += part;
        }
        return text;
    }
}
