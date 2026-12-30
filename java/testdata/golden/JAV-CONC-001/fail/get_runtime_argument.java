// java-kind: library

package com.example;

public class GetRuntimeArgument {
    public void install(Runnable task) {
        Runtime.getRuntime(1).addShutdownHook(new Thread(task));
    }
}
