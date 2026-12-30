// java-kind: library

package com.example;

public class QualifiedHookClass {
    private static class Hook extends Thread {
    }

    public void install() {
        Runtime.getRuntime().addShutdownHook(new pkg.Hook());
    }
}
