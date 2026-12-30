// java-kind: library

package com.example;

import java.util.concurrent.ThreadFactory;

public class WrapperArgument implements ThreadFactory {
    private static class Wrapper {
        Wrapper(Thread thread) {
        }
    }

    @Override
    public Thread newThread(Runnable task) {
        Wrapper wrapper = new Wrapper(new Thread(task)) {
        };
        return Thread.currentThread();
    }
}
