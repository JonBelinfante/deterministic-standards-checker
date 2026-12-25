// java-kind: library

package com.example;

public class StaticSynchronized {
    private static int counter;

    public static synchronized int next() {
        return counter++;
    }
}
