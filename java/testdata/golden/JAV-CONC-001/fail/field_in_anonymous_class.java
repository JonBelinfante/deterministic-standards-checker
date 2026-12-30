// java-kind: library

package com.example;

import java.util.concurrent.ThreadFactory;

public class FieldInAnonymousClass implements ThreadFactory {
    @Override
    public Thread newThread(Runnable task) {
        return new Object() {
            private final Thread thread = new Thread(task);
        }.thread;
    }
}
