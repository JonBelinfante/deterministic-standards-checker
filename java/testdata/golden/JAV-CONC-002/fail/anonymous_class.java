// java-kind: library

package com.example;

public class AnonymousClass {
    public Runnable task() {
        return new Runnable() {
            @Override
            public synchronized void run() {
            }
        };
    }
}
