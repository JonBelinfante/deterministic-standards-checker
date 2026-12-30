// java-kind: library

package com.example;

public class LocalVariable {
    public void run(Runnable task) {
        Thread worker = new Thread(task);
        worker.start();
    }
}
