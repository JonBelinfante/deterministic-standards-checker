// java-kind: library

package com.example;

public class MultiLineReceiver {
    public void run(Exception e) {
        e
            .getCause()
            .printStackTrace();
    }
}
