// java-kind: library

package com.example;

public class HookClass {
    private static final class CleanupHook extends Thread {
    }

    public void install() {
        Runtime.getRuntime().addShutdownHook(new CleanupHook());
    }
}
