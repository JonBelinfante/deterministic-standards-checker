// java-kind: library

package com.example;

public class HookAnonymousThread {
    public void install() {
        Runtime.getRuntime().addShutdownHook(new Thread() {
            @Override
            public void run() {
            }
        });
    }
}
