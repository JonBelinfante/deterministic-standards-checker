// java-kind: library

package com.example;

public class ConditionalInDeclaration {
    public String pick(String name, String fallback) {
        String value = name != null ? name : fallback;
        return value;
    }
}
