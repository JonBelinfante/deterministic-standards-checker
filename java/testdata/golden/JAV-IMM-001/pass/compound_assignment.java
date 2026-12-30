// java-kind: library

package com.example;

public class CompoundAssignment {
    private int count = 0;

    public void add(int amount) {
        count += amount;
    }

    public int count() {
        return count;
    }
}
