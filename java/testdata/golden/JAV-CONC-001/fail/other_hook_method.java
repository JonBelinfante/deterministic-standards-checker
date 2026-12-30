// java-kind: library

package com.example;

public class OtherHookMethod {
    public void remove(Runnable task) {
        Runtime.getRuntime().removeShutdownHook(new Thread(task));
    }
}
