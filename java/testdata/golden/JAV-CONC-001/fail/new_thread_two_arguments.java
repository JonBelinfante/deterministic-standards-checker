// java-kind: library

package com.example;

public class NewThreadTwoArguments {
    public void run(Runnable task) {
        new Thread(task, "worker").start();
    }
}
