// java-kind: library

package com.example;

public class OverloadsFirstAnnotated {
    @Deprecated
    private int scale(int value) {
        return value;
    }

    private int scale(String value) {
        return 0;
    }
}
