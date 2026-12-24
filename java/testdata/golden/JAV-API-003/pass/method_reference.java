// java-kind: library

package com.example;

public class MethodReference {
    public void run() {
        Runnable action = this::finalize;
    }
}
