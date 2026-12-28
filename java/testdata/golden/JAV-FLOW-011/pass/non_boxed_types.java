// java-kind: library

package com.example;

public class NonBoxedTypes {
    boolean strings(String a, String b) {
        return a == b;
    }

    boolean objects(Object c, Object d) {
        return c == d;
    }

    boolean numbers(Number e, Number f) {
        return e == f;
    }

    boolean lists(java.util.List<Integer> g, java.util.List<Integer> h) {
        return g == h;
    }
}
