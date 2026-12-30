// java-kind: library

package com.example;

public class NearMiss {
    public Thread createThread(Runnable task) {
        return new Thread(task);
    }

    public Thread newThreads(Runnable task) {
        return new Thread(task);
    }
}
