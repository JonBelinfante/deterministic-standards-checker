// java-kind: library

package com.example;

public class QualifiedRuntimeDeclared {
    private static final class Runtime {
    }

    public void install(Runnable task) {
        java.lang.Runtime.getRuntime().addShutdownHook(new Thread(task));
    }
}
