// java-kind: library

package com.example;

public class Mixed {
    private static final class Worker extends Thread {
    }

    public void run(Runnable task) {
        new Thread(task).start();
    }
}
