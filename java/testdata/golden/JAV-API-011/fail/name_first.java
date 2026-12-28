// java-kind: library

package com.example;

public class NameFirst {
    public String run(String prefix, int count) {
        return String.format(prefix + ": %s", count);
    }
}
