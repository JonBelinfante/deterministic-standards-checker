// java-kind: library

package com.example;

import java.util.concurrent.ThreadFactory;
import java.util.function.Supplier;

public class AnonymousClassInNewThread implements ThreadFactory {
    @Override
    public Thread newThread(Runnable task) {
        return new Supplier<Thread>() {
            @Override
            public Thread get() {
                return new Thread(task);
            }
        }.get();
    }
}
