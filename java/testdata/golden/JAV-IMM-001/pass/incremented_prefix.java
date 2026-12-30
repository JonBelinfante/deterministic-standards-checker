// java-kind: library

package com.example;

public class IncrementedPrefix {
    private int count = 0;

    public void bump() {
        ++count;
    }

    public int count() {
        return count;
    }
}
