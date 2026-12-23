// java-kind: library

package com.example;

public class SynchronizedBlockIsNotAModifier {
    void run() {
        final Object lock = new Object();
        synchronized (lock) {
            go();
        }
    }
}
