// java-kind: library

package com.example;

import java.util.function.Function;

public class ThreadConstructorReference {
    public Thread make(Runnable task) {
        Function<Runnable, Thread> maker = Thread::new;
        return maker.apply(task);
    }
}
