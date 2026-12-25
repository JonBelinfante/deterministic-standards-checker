// java-kind: library

package com.example;

public class HookVariable {
    public void install(Runnable task) {
        Thread hook = new Thread(task);
        Runtime.getRuntime().addShutdownHook(hook);
    }
}
