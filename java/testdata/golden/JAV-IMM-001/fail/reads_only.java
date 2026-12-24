// java-kind: library

package com.example;

public class ReadsOnly {
    private int count = 0;

    public boolean isEmpty() {
        return count == 0;
    }

    public int next() {
        return count + 1;
    }

    public boolean same(ReadsOnly other) {
        return count == other.count;
    }
}
