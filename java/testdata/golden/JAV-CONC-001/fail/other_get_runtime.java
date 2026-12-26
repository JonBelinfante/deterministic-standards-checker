// java-kind: library

package com.example;

public class OtherGetRuntime {
    public void install(Runnable task) {
        Other.getRuntime().addShutdownHook(new Thread(task));
    }
}
