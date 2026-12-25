// java-kind: library

package com.example;

public class PublicAmongOthers {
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

    public synchronized void reset() {
        count = 0;
    }
}
