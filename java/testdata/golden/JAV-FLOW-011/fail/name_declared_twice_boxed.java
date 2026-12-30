// java-kind: library

package com.example;

public class NameDeclaredTwiceBoxed {
    boolean first(Integer value, Integer other) {
        return value == other;
    }

    boolean second(Integer value, Integer other) {
        return value != other;
    }
}
