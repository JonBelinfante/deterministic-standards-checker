// java-kind: library

package com.example;

public class UnnamedPatternVariable {
    record Box(Object value) { }

    boolean isBox(Object o) {
        return o instanceof Box(Object _);
    }
}
