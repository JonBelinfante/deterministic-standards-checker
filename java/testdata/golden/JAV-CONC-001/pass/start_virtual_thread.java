// java-kind: library

package com.example;

public class StartVirtualThread {
    public Thread run(Runnable task) {
        return Thread.startVirtualThread(task);
    }
}
