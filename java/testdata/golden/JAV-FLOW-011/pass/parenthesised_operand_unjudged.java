// java-kind: library

package com.example;

public class ParenthesisedOperandUnjudged {
    boolean left(Integer a, Integer b) {
        return (a) == b;
    }

    boolean right(Integer a, Integer b) {
        return a == (b);
    }
}
