// java-kind: library

package com.example;

import java.util.concurrent.ThreadFactory;
import java.util.function.Supplier;

public class LambdaInNewThread implements ThreadFactory {
    @Override
    public Thread newThread(Runnable task) {
        Supplier<Thread> maker = () -> new Thread(task);
        return maker.get();
    }
}
