// java-kind: library

package com.example;

public class OverloadsAllAnnotated {
    @Deprecated
    private int scale(int value) {
        return value;
    }

    @SuppressWarnings("unused")
    private int scale(String value) {
        return 0;
    }
}
