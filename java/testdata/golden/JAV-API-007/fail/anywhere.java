// java-kind: library

package com.example;

public class Anywhere {
    static {
        System.out.println("loaded");
    }

    public Anywhere() {
        System.err.println("created");
    }

    public void run() {
        Runnable task = () -> {
            System.out.println("run");
        };
        task.run();
    }
}
