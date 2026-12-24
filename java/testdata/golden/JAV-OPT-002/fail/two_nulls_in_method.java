// java-kind: library

package com.example;

public class TwoNullsInMethod {
    public String find(String key) {
        if (key.isEmpty()) {
            return null;
        }
        return null;
    }
}
