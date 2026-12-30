// java-kind: library

package com.example;

public class WithLiteral {
    boolean number(Integer a) {
        return a == 1000;
    }

    boolean letter(Character c) {
        return c != 'x';
    }

    boolean ratio(Double d) {
        return d == 1.5;
    }
}
