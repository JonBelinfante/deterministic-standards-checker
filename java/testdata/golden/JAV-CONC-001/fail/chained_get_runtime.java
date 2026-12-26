// java-kind: library

package com.example;

public class ChainedGetRuntime {
    public void install(Runnable task) {
        Runtime.make().getRuntime().addShutdownHook(new Thread(task));
    }
}
