// java-kind: library

package com.example;

public class TwoUnnamedPatterns {
    record Pair(Object left, Object right) { }

    boolean isPair(Object o) {
        return o instanceof Pair(_, _);
    }
}
