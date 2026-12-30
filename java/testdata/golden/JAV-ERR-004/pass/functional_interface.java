// java-kind: library

package com.example;

@FunctionalInterface
public interface FunctionalInterfaceMethod {
    void run() throws Throwable;

    @java.lang.FunctionalInterface
    interface Nested {
        public abstract String call(String text) throws Throwable;
    }
}
