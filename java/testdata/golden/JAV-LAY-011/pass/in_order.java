// java-kind: library

package com.example;

public abstract class InOrder {
    public static final int FIRST = 0;
    private transient volatile int second;
    protected abstract void run();

    public static synchronized void show() {
    }

    public native void call();

    public strictfp void compute() {
    }
}
