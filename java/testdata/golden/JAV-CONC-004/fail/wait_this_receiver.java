// java-kind: library

package com.example;

public class WaitThisReceiver {
    synchronized void block() throws InterruptedException {
        this.wait();
    }
}
