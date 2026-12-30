// java-kind: library

package com.example;

public class OtherRuntimeMethod {
    public void install(Runnable task) {
        Runtime.other().addShutdownHook(new Thread(task));
    }
}
