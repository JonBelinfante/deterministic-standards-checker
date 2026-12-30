// java-kind: library

package com.example;

public class NewReceiver {
    public void run() {
        new IllegalStateException("failed").printStackTrace();
    }
}
