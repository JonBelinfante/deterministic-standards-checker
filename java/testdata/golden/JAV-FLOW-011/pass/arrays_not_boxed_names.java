// java-kind: library

package com.example;

public class ArraysNotBoxedNames {
    boolean arrays(Integer[] a, Integer[] b) {
        return a == b;
    }

    boolean elements(Integer[] c, Integer[] d) {
        return c[0] == d[0];
    }

    boolean varargs(Integer[] e, Integer... f) {
        return e == f;
    }
}
