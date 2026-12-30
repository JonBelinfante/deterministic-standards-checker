// java-kind: library

package com.example;

public class ThisBlock {
    private int count;

    public void increment() {
        synchronized (this) {
            count++;
        }
    }
}
