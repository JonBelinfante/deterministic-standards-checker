// java-kind: library

package com.example;

public class MethodReference {
    private final Object lock = new Object();

    interface Action {
        void run() throws InterruptedException;
    }

    Action action() {
        return lock::wait;
    }
}
