// java-kind: library

package com.example;

public class DecrementedPrefix {
    private int count = 0;

    public void drop() {
        --count;
    }

    public int count() {
        return count;
    }
}
