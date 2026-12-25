// java-kind: library

package com.example;

public class HookRuntimeVariable {
    public void install(Runnable task) {
        Runtime rt = Runtime.getRuntime();
        rt.addShutdownHook(new Thread(task));
    }
}
