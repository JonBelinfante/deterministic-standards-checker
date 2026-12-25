package com.example;

public class NoKindLine {
    public void run(Runnable task) {
        new Thread(task).start();
    }
}
