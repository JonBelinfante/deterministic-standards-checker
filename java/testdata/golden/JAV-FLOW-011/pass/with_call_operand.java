// java-kind: library

package com.example;

public class WithCallOperand {
    boolean bothCalls(Integer a, Integer b) {
        return a.intValue() == b.intValue();
    }

    boolean callOnRight(Integer c) {
        return c == lookup();
    }

    boolean callOnLeft(Integer d) {
        return lookup() == d;
    }

    Integer lookup() {
        return null;
    }
}
