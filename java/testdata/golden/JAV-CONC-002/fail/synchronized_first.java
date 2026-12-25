// java-kind: library

package com.example;

public class SynchronizedFirst {
    private int count;

    synchronized public void increment() {
        count++;
    }
}
