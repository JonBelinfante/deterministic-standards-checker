// java-kind: library

package com.example;

public class HookInnerThread {
    public void install(Runnable task) {
        Runtime.getRuntime().addShutdownHook(new Thread(() -> new Thread(task).start()));
    }
}
