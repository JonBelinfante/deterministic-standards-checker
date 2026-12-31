// java-kind: library

package com.example;

@FunctionalInterface
public interface FunctionalInterfaceOtherMethods {
    void run() throws Throwable;

    default void runTwice() throws Throwable {
        run();
        run();
    }

    static void runOne(Runnable task) throws Throwable {
        task.run();
    }
}
