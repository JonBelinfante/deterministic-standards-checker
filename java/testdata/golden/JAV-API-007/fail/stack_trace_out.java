// java-kind: library

package com.example;

public class StackTraceOut {
    public void run(Exception error) {
        error.printStackTrace(System.out);
    }
}
