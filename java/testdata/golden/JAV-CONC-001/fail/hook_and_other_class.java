// java-kind: library

package com.example;

public class HookAndOtherClass {
    private static final class CleanupHook extends Thread {
    }

    private static final class Worker extends Thread {
    }

    public void install() {
        Runtime.getRuntime().addShutdownHook(new CleanupHook());
    }
}
