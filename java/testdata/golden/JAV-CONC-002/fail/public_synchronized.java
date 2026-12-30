// java-kind: library

package com.example;

public class PublicSynchronized {
    private int count;

    public synchronized void increment() {
        count++;
    }
}
