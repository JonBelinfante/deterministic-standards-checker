// java-kind: library

package com.example;

public class StackTraceNoReceiver extends Exception {
    public void run() {
        printStackTrace(System.err);
    }
}
