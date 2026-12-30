// java-kind: library

package com.example;

import java.util.concurrent.ThreadFactory;

public class AnonymousFactory {
    public ThreadFactory factory() {
        return new ThreadFactory() {
            @Override
            public Thread newThread(Runnable task) {
                return new Thread(task);
            }
        };
    }
}
