// java-kind: library

package com.example;

public class WaitInExpressionLambda {
    private final Object lock = new Object();
    private boolean running;

    interface Action {
        void run() throws InterruptedException;
    }

    void start() {
        while (running) {
            Action action = () -> lock.wait();
        }
    }
}
