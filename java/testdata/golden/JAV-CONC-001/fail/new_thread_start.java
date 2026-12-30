// java-kind: library

package com.example;

public class NewThreadStart {
    public void run(Runnable task) {
        new Thread(task).start();
    }
}
