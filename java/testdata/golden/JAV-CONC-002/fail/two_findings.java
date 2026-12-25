// java-kind: library

package com.example;

public class TwoFindings {
    private int count;

    public synchronized void increment() {
        count++;
    }

    public synchronized void decrement() {
        count--;
    }
}
