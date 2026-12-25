// java-kind: library

package com.example;

public class NonPublicSynchronized {
    private int count;

    private synchronized void bump() {
        count++;
    }

    protected synchronized void drop() {
        count--;
    }

    synchronized void clear() {
        count = 0;
    }
}
