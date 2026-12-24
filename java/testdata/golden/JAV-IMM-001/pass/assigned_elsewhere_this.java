// java-kind: library

package com.example;

public class AssignedElsewhereThis {
    private int count = 0;

    public void reset() {
        this.count = 1;
    }

    public int count() {
        return count;
    }
}
