// java-kind: library

package com.example;

public class InTryExisting {
    String join(String[] parts, AutoCloseable lock) throws Exception {
        String text = "";
        for (String part : parts) {
            try (lock) {
                text += part;
            }
        }
        return text;
    }
}
