// java-kind: library

package com.example;

public class FinalSynchronized {
    private int count;

    public final synchronized int get() {
        return count;
    }
}
