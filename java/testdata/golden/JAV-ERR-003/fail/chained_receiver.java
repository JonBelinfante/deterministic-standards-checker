// java-kind: library

package com.example;

public class ChainedReceiver {
    public void run(Exception e) {
        e.getCause().printStackTrace();
    }
}
