// java-kind: library

package com.example;

public class IncrementedThis {
    private int count = 0;

    public void bump() {
        this.count++;
    }

    public int count() {
        return count;
    }
}
