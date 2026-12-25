// java-kind: library

package com.example;

public class TwoFindings {
    public void run(Runnable task) {
        new Thread(task).start();
        new Thread(task).start();
    }
}
