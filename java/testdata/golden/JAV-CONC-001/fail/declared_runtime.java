// java-kind: library

package com.example;

public class DeclaredRuntime {
    private static final class Runtime {
        static Runtime getRuntime() {
            return new Runtime();
        }

        void addShutdownHook(Thread hook) {
        }
    }

    public void install(Runnable task) {
        Runtime.getRuntime().addShutdownHook(new Thread(task));
    }
}
