// java-kind: library

package com.example;

public class NotParsed {
    private final Object lock = new Object();

    void block() throws InterruptedException {
        lock.wait();
        int count = ;
    }
}
