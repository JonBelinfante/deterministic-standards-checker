// java-kind: library

package com.example;

public final class MultipleDeclarators {
    private final int first, second;

    public MultipleDeclarators(int first, int second) {
        this.first = first;
        this.second = second;
    }

    public int first() {
        return first;
    }

    public int second() {
        return second;
    }
}
