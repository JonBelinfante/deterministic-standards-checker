// java-kind: library

package com.example;

public class IncrementedOther {
    private int count = 0;

    public void bump(IncrementedOther other) {
        other.count++;
    }

    public int count() {
        return count;
    }
}
