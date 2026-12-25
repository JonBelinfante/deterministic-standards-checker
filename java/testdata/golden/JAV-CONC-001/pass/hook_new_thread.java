// java-kind: library

package com.example;

public class HookNewThread {
    public void install(Runnable task) {
        Runtime.getRuntime().addShutdownHook(new Thread(task));
    }
}
