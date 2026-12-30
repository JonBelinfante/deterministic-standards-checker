// java-kind: library

package com.example;

public class QualifiedString {
    public String run(String name, int count) {
        return java.lang.String.format("user " + name, count);
    }
}
