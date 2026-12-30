// java-kind: library

package com.example;

public class OfVirtual {
    public Thread run(Runnable task) {
        return Thread.ofVirtual().start(task);
    }
}
