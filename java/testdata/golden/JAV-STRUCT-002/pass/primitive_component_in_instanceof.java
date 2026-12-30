// java-kind: library

package com.example;

public class PrimitiveComponentInInstanceof {
    record Point(int x, int y) { }

    boolean isPoint(Object o) {
        return o instanceof Point(int x, int y);
    }
}
