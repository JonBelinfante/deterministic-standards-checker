// java-kind: library

package com.example;

public class OfPlatform {
    public Thread run(Runnable task) {
        return Thread.ofPlatform().name("worker").start(task);
    }
}
