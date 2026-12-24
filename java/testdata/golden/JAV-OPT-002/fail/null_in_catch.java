// java-kind: library

package com.example;

public class NullInCatch {
    public Integer parse(String text) {
        try {
            return Integer.valueOf(text);
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
