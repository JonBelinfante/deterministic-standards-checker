// java-kind: library

package com.example;

public class EnhancedForUnbraced {
    String join(String[] parts) {
        String text = "";
        for (String part : parts) text += part;
        return text;
    }
}
