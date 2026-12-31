// java-kind: library

package com.example;

@FunctionalInterface
public interface FunctionalPrivateMethod {
    void run();

    private void runAll() throws Throwable {
        run();
    }
}
