// java-kind: library

package com.example;

public class ImplementsRunnable implements Runnable, Thread.UncaughtExceptionHandler {
    @Override
    public void run() {
    }

    @Override
    public void uncaughtException(Thread thread, Throwable error) {
    }
}
