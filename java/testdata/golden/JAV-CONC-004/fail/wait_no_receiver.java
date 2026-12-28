// java-kind: library

package com.example;

public class WaitNoReceiver {
    synchronized void block() throws InterruptedException {
        wait();
    }
}
