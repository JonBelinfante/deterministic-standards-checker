// java-kind: library

package com.example;

import java.util.concurrent.ThreadFactory;

public class NewThreadMethod implements ThreadFactory {
    @Override
    public Thread newThread(Runnable task) {
        return new Thread(task);
    }
}
