// java-kind: library

package com.example;

public class NullFirst {
    public String pick(String name, String fallback) {
        return name == null ? fallback : name;
    }
}
