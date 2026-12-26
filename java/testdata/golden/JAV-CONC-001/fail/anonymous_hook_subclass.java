// java-kind: library

package com.example;

public class AnonymousHookSubclass {
    private static class Runner extends Thread {
    }

    public void install() {
        Runtime.getRuntime().addShutdownHook(new Runner() {
        });
    }
}
