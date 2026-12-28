// java-kind: library

package com.example;

public class StackTraceErr {
    public void run(Exception error) {
        error.printStackTrace(System.err);
    }
}
