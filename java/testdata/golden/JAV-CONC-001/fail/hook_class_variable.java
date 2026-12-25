// java-kind: library

package com.example;

public class HookClassVariable {
    private static final class CleanupHook extends Thread {
    }

    public void install() {
        CleanupHook hook = new CleanupHook();
        Runtime.getRuntime().addShutdownHook(hook);
    }
}
