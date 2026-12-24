// java-kind: library

package com.example;

public class NotNullFirst {
    public String pick(String name, String fallback) {
        return name != null ? name : fallback;
    }
}
