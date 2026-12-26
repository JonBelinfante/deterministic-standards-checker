// java-kind: library

package com.example;

public class FooRuntime {
    public void install(Runnable task) {
        foo.Runtime.getRuntime().addShutdownHook(new Thread(task));
    }
}
