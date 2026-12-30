// java-kind: library

package com.example;

public class AnnotatedNeighbour {
    @Deprecated
    private int old = 0;

    private int fresh = 0;

    public int total() {
        return old + fresh;
    }
}
