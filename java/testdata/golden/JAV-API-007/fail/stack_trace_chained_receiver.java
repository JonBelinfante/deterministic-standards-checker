// java-kind: library

package com.example;

public class StackTraceChainedReceiver {
    public void run(Exception error) {
        error.getCause().printStackTrace(System.err);
    }
}
