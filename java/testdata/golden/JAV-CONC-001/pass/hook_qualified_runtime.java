// java-kind: library

package com.example;

public class HookQualifiedRuntime {
    public void install(Runnable task) {
        java.lang.Runtime.getRuntime().addShutdownHook(new Thread(task));
    }
}
